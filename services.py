from database import db
from models import Medicine, InventoryItem, Patient, DispenseRecord
import datetime

class PharmacyService:
    @staticmethod
    def search_medicines(term=""):
        term = term.strip().lower()
        if not term:
            # Return top 100 items by default to prevent UI lag
            query = "SELECT * FROM medicines_master LIMIT 100"
            rows = db.execute_query(query)
        else:
            query = """
                SELECT * FROM medicines_master 
                WHERE commercial_name_en LIKE ? 
                   OR commercial_name_ar LIKE ? 
                   OR scientific_name LIKE ? 
                   OR manufacturer LIKE ?
                LIMIT 100
            """
            like_term = f"%{term}%"
            rows = db.execute_query(query, (like_term, like_term, like_term, like_term))
            
        return [Medicine.from_row(row) for row in rows]

    @staticmethod
    def get_inventory(term=""):
        term = term.strip().lower()
        if not term:
            query = "SELECT * FROM inventory"
            rows = db.execute_query(query)
        else:
            query = """
                SELECT * FROM inventory 
                WHERE trade_name LIKE ? 
                   OR scientific_name LIKE ? 
                   OR manufacturer LIKE ?
            """
            like_term = f"%{term}%"
            rows = db.execute_query(query, (like_term, like_term, like_term))
            
        return [InventoryItem.from_row(row) for row in rows]

    @staticmethod
    def get_active_stock(term=""):
        # Returns inventory where quantity_available > 0 and status is not Expired/Cancelled
        term = term.strip().lower()
        if not term:
            query = "SELECT * FROM inventory WHERE quantity_available > 0 AND status != 'Expired' AND status != 'Cancelled'"
            rows = db.execute_query(query)
        else:
            query = """
                SELECT * FROM inventory 
                WHERE quantity_available > 0 AND status != 'Expired' AND status != 'Cancelled'
                  AND (trade_name LIKE ? OR scientific_name LIKE ? OR manufacturer LIKE ?)
            """
            like_term = f"%{term}%"
            rows = db.execute_query(query, (like_term, like_term, like_term))
            
        return [InventoryItem.from_row(row) for row in rows]

    @staticmethod
    def get_all_patients():
        query = "SELECT * FROM patients"
        rows = db.execute_query(query)
        return [Patient.from_row(row) for row in rows]

    @staticmethod
    def get_dispensing_log():
        query = "SELECT * FROM dispensing"
        rows = db.execute_query(query)
        return [DispenseRecord.from_row(row) for row in rows]

    @staticmethod
    def get_patient_history(patient_name):
        query = "SELECT * FROM dispensing WHERE patient_name = ?"
        rows = db.execute_query(query, (patient_name,))
        return [DispenseRecord.from_row(row) for row in rows]

    @staticmethod
    def get_dashboard_metrics():
        metrics = {}
        # Total medicines
        res = db.execute_query("SELECT COUNT(*) as cnt FROM medicines_master")
        metrics["total_medicines"] = res[0]["cnt"] if res else 0
        
        # Available stock
        res = db.execute_query("SELECT SUM(quantity_available) as sum_qty FROM inventory")
        metrics["available_stock"] = res[0]["sum_qty"] if res and res[0]["sum_qty"] is not None else 0
        
        # Available stock batches count
        res = db.execute_query("SELECT COUNT(*) as cnt FROM inventory WHERE status = 'Available'")
        metrics["available_batches"] = res[0]["cnt"] if res else 0
        
        # Low stock batches
        res = db.execute_query("SELECT COUNT(*) as cnt FROM inventory WHERE status = 'Low Stock'")
        metrics["low_stock"] = res[0]["cnt"] if res else 0
        
        # Expiring soon
        res = db.execute_query("SELECT COUNT(*) as cnt FROM inventory WHERE status = 'Expiring Soon'")
        metrics["expiring_soon"] = res[0]["cnt"] if res else 0
        
        # Expired
        res = db.execute_query("SELECT COUNT(*) as cnt FROM inventory WHERE status = 'Expired'")
        metrics["expired"] = res[0]["cnt"] if res else 0
        
        # Patients
        res = db.execute_query("SELECT COUNT(*) as cnt FROM patients")
        metrics["patients"] = res[0]["cnt"] if res else 0
        
        return metrics

    @staticmethod
    def get_shortage_items():
        # Available quantity <= 10 or status is Low Stock / Out of Stock (excluding Cancelled)
        query = "SELECT * FROM inventory WHERE (quantity_available <= 10 AND status != 'Cancelled') OR (status IN ('Low Stock', 'Out of Stock') AND status != 'Cancelled')"
        rows = db.execute_query(query)
        return [InventoryItem.from_row(row) for row in rows]

    @staticmethod
    def get_inventory_status(qty_avail, expiry_str):
        if qty_avail <= 0:
            return "Out of Stock"
        try:
            exp_date = datetime.datetime.strptime(expiry_str, "%Y-%m-%d").date()
            today = datetime.date.today()
            if exp_date < today:
                return "Expired"
            elif exp_date <= today + datetime.timedelta(days=90):
                return "Expiring Soon"
        except Exception:
            pass
        if qty_avail <= 10:
            return "Low Stock"
        return "Available"

    @staticmethod
    def add_donation(med_id, qty, expiry, batch, shelf, donor, notes):
        rows = db.execute_query("SELECT inventory_id FROM inventory")
        next_num = 10001
        if rows:
            max_val = 0
            for row in rows:
                inv_id = row["inventory_id"]
                if inv_id.startswith("INV-"):
                    try:
                        num = int(inv_id.split("-")[1])
                        if num > max_val:
                            max_val = num
                    except Exception:
                        pass
            if max_val > 0:
                next_num = max_val + 1
        
        new_inv_id = f"INV-{next_num}"
        
        try:
            med_int_id = int(med_id.split("-")[1])
        except Exception:
            raise ValueError(f"Invalid medicine ID format: {med_id}")
            
        med_rows = db.execute_query("SELECT * FROM medicines_master WHERE id = ?", (med_int_id,))
        if not med_rows:
            raise ValueError(f"Medicine not found in database: {med_id}")
            
        med = med_rows[0]
        trade_name = med["commercial_name_en"]
        scientific = med["scientific_name"]
        manufacturer = med["manufacturer"]
        
        status = PharmacyService.get_inventory_status(qty, expiry)
        donation_date = datetime.date.today().strftime("%Y-%m-%d")
        
        query = """
            INSERT INTO inventory (
                inventory_id, medicine_id, trade_name, scientific_name, manufacturer,
                batch_number, expiry_date, quantity_received, quantity_dispensed,
                quantity_available, shelf_location, donor_name, donation_date, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        params = (
            new_inv_id, med_id, trade_name, scientific, manufacturer,
            batch, expiry, qty, 0, qty, shelf, donor, donation_date, status
        )
        
        db.execute_non_query(query, params)
        return new_inv_id

    @staticmethod
    def dispense_medicine(patient_name, inventory_id, qty, disp_by, notes):
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM inventory WHERE inventory_id = ?", (inventory_id,))
            row = cursor.fetchone()
            if not row:
                raise ValueError(f"Inventory item not found: {inventory_id}")
                
            qty_avail = row["quantity_available"]
            qty_disp = row["quantity_dispensed"]
            expiry = row["expiry_date"]
            trade_name = row["trade_name"]
            batch = row["batch_number"]
            
            if qty_avail < qty:
                raise ValueError(f"Insufficient stock! Available: {qty_avail}, Requested: {qty}")
                
            new_avail = qty_avail - qty
            new_disp = qty_disp + qty
            
            new_status = PharmacyService.get_inventory_status(new_avail, expiry)
            
            cursor.execute("""
                UPDATE inventory 
                SET quantity_available = ?, quantity_dispensed = ?, status = ?
                WHERE inventory_id = ?
            """, (new_avail, new_disp, new_status, inventory_id))
            
            cursor.execute("SELECT dispense_id FROM dispensing")
            rows = cursor.fetchall()
            next_num = 10001
            if rows:
                max_val = 0
                for r in rows:
                    disp_id = r["dispense_id"]
                    if disp_id.startswith("DSP-"):
                        try:
                            num = int(disp_id.split("-")[1])
                            if num > max_val:
                                max_val = num
                        except Exception:
                            pass
                if max_val > 0:
                    next_num = max_val + 1
                    
            new_disp_id = f"DSP-{next_num}"
            disp_date = datetime.date.today().strftime("%Y-%m-%d")
            
            cursor.execute("""
                INSERT INTO dispensing (
                    dispense_id, dispense_date, patient_name, inventory_id,
                    trade_name, batch_number, quantity_dispensed, dispensed_by, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                new_disp_id, disp_date, patient_name, inventory_id,
                trade_name, batch, qty, disp_by, notes
            ))
            
            conn.commit()
            return new_disp_id
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def register_patient(name, phone, age, diseases, meds):
        rows = db.execute_query("SELECT patient_id FROM patients")
        next_num = 1001
        if rows:
            max_val = 0
            for row in rows:
                pat_id = row["patient_id"]
                if pat_id.startswith("PAT-"):
                    try:
                        num = int(pat_id.split("-")[1])
                        if num > max_val:
                            max_val = num
                    except Exception:
                        pass
            if max_val > 0:
                next_num = max_val + 1
                
        new_pat_id = f"PAT-{next_num}"
        
        query = """
            INSERT INTO patients (patient_id, patient_name, phone_number, age, chronic_diseases, monthly_medicines)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (new_pat_id, name, phone, age if age else None, diseases, meds)
        db.execute_non_query(query, params)
        
        return Patient(new_pat_id, name, phone, age, diseases, meds)

    @staticmethod
    def verify_database_schema(db_path):
        import sqlite3
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = {row[0] for row in cursor.fetchall()}
            conn.close()
            required = {"medicines_master", "inventory", "patients", "dispensing"}
            return required.issubset(tables)
        except Exception:
            return False

    @staticmethod
    def backup_database(dest_path):
        import shutil
        shutil.copy2(db.db_path, dest_path)

    @staticmethod
    def restore_database(src_path):
        if not PharmacyService.verify_database_schema(src_path):
            raise ValueError("The selected file is not a valid Pharmacy database backup (missing required tables).")
        import shutil
        shutil.copy2(src_path, db.db_path)

    @staticmethod
    def run_auto_backup():
        import os
        import shutil
        import glob
        from datetime import datetime
        
        import sys
        if getattr(sys, 'frozen', False):
            exe_dir = os.path.dirname(sys.executable)
            backup_dir = os.path.join(exe_dir, "backups")
        else:
            backup_dir = r"e:\الصيدليه\backups"
        os.makedirs(backup_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"auto_backup_{timestamp}.db"
        dest_path = os.path.join(backup_dir, backup_filename)
        
        if os.path.exists(db.db_path):
            shutil.copy2(db.db_path, dest_path)
            
        pattern = os.path.join(backup_dir, "auto_backup_*.db")
        backups = glob.glob(pattern)
        backups.sort()
        
        while len(backups) > 10:
            oldest = backups.pop(0)
            try:
                os.remove(oldest)
            except Exception:
                pass

    @staticmethod
    def reverse_dispensing(disp_id):
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM dispensing WHERE dispense_id = ?", (disp_id,))
            disp_row = cursor.fetchone()
            if not disp_row:
                raise ValueError(f"Dispensing record not found: {disp_id}")
            
            notes = disp_row["notes"] or ""
            if notes.startswith("[CANCELLED"):
                raise ValueError("This dispensing transaction has already been cancelled.")
            
            qty = disp_row["quantity_dispensed"]
            inv_id = disp_row["inventory_id"]
            
            cursor.execute("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
            inv_row = cursor.fetchone()
            if not inv_row:
                raise ValueError(f"Associated inventory batch not found: {inv_id}")
            
            if inv_row["status"] == "Cancelled":
                raise ValueError(f"Cannot cancel dispensing: the associated donation batch {inv_id} has been cancelled.")
            
            # Restore stock
            new_avail = inv_row["quantity_available"] + qty
            new_disp = max(0, inv_row["quantity_dispensed"] - qty)
            new_status = PharmacyService.get_inventory_status(new_avail, inv_row["expiry_date"])
            
            cursor.execute("""
                UPDATE inventory
                SET quantity_available = ?, quantity_dispensed = ?, status = ?
                WHERE inventory_id = ?
            """, (new_avail, new_disp, new_status, inv_id))
            
            # Mark dispensing log as cancelled
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            audit_note = f"[CANCELLED on {timestamp}. Original Qty: {qty}]"
            new_notes = f"{audit_note} {notes}".strip()
            
            cursor.execute("""
                UPDATE dispensing
                SET notes = ?
                WHERE dispense_id = ?
            """, (new_notes, disp_id))
            
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def reverse_donation(inv_id):
        conn = db.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
            inv_row = cursor.fetchone()
            if not inv_row:
                raise ValueError(f"Inventory item not found: {inv_id}")
            
            status = inv_row["status"]
            if status == "Cancelled":
                raise ValueError("This donation has already been cancelled.")
            
            qty_avail = inv_row["quantity_available"]
            if qty_avail <= 0:
                raise ValueError("Cannot reverse donation: No available stock remains (already fully dispensed or out of stock).")
            
            qty_rec = inv_row["quantity_received"]
            donor_name = inv_row["donor_name"] or ""
            
            # Mark donation as cancelled and reduce stock safely
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            audit_info = f"[CANCELLED on {timestamp}. Original Qty: {qty_rec}, Reduced: {qty_avail}]"
            new_donor = f"{audit_info} {donor_name}".strip()
            
            cursor.execute("""
                UPDATE inventory
                SET quantity_available = 0, status = 'Cancelled', donor_name = ?
                WHERE inventory_id = ?
            """, (new_donor, inv_id))
            
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    @staticmethod
    def get_monthly_reminders():
        # Get dispensing log
        logs = PharmacyService.get_dispensing_log()
        
        # Group logs by (patient_name, trade_name)
        from collections import defaultdict
        patient_med_history = defaultdict(list)
        
        for log in logs:
            # Skip cancelled dispensing transactions! (If log.notes starts with [CANCELLED, skip it)
            if log.notes and log.notes.startswith("[CANCELLED"):
                continue
            patient_med_history[(log.patient, log.trade_name)].append(log.date)
            
        reminders = []
        today = datetime.date.today()
        
        for (patient, med), dates in patient_med_history.items():
            if len(dates) >= 2:
                # Find the last dispensing date
                parsed_dates = []
                for d_str in dates:
                    try:
                        p_date = datetime.datetime.strptime(d_str, "%Y-%m-%d").date()
                        parsed_dates.append(p_date)
                    except Exception:
                        pass
                if not parsed_dates:
                    continue
                last_date = max(parsed_dates)
                
                # Check if it was 25 to 35 days ago (refill due this week)
                days_since = (today - last_date).days
                if 25 <= days_since <= 35:
                    reminders.append({
                        "patient": patient,
                        "medicine": med,
                        "last_dispense_date": last_date.strftime("%Y-%m-%d")
                    })
                    
        return reminders

    @staticmethod
    def get_daily_activity():
        today_str = datetime.date.today().strftime("%Y-%m-%d")
        
        # Connect to DB and fetch counts
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Total dispensing operations, patients served, and medicines dispensed today (excluding cancelled)
        cursor.execute("""
            SELECT COUNT(*), COUNT(DISTINCT patient_name), SUM(quantity_dispensed)
            FROM dispensing 
            WHERE dispense_date = ? AND (notes IS NULL OR notes NOT LIKE '[CANCELLED%')
        """, (today_str,))
        disp_row = cursor.fetchone()
        disp_ops = disp_row[0] or 0
        patients_served = disp_row[1] or 0
        meds_dispensed = disp_row[2] or 0
        
        # Donations received today (excluding cancelled)
        cursor.execute("""
            SELECT SUM(quantity_received)
            FROM inventory
            WHERE donation_date = ? AND status != 'Cancelled'
        """, (today_str,))
        don_row = cursor.fetchone()
        donations_received = don_row[0] or 0
        
        conn.close()
        
        return {
            "dispensing_ops": disp_ops,
            "patients_served": patients_served,
            "meds_dispensed": meds_dispensed,
            "donations_received": donations_received
        }

pharmacy_service = PharmacyService()
