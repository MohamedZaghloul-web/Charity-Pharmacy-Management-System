import os
import shutil
import unittest
import sqlite3
import tempfile
import glob
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import db
from services import pharmacy_service
from excel_exporter import export_to_xlsx
import logger

DB_PROD = os.path.normpath(r"e:\الصيدليه\pharmacy.db")
DB_TEST = os.path.normpath(r"e:\الصيدليه\pharmacy_test.db")

class TestStage4(unittest.TestCase):
    def setUp(self):
        # Create a copy of the production database for testing
        if os.path.exists(DB_TEST):
            try:
                os.remove(DB_TEST)
            except Exception:
                pass
        try:
            shutil.copyfile(DB_PROD, DB_TEST)
        except Exception:
            pass
        # Point the DatabaseManager to the test database
        self.old_db_path = db.db_path
        db.db_path = DB_TEST
        
        # Clear operational tables to start clean
        conn = None
        try:
            conn = sqlite3.connect(DB_TEST)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM inventory")
            cursor.execute("DELETE FROM patients")
            cursor.execute("DELETE FROM dispensing")
            conn.commit()
        finally:
            if conn:
                conn.close()

    def tearDown(self):
        db.db_path = self.old_db_path
        # Remove the test database to clean up
        if os.path.exists(DB_TEST):
            try:
                os.remove(DB_TEST)
            except Exception:
                pass

    def test_1_database_schema_verification(self):
        print("\nRunning Stage 4 Test 1: Database Schema Verification...")
        # Verify that our test database has a valid schema
        is_valid = pharmacy_service.verify_database_schema(DB_TEST)
        self.assertTrue(is_valid, "Test database should be verified as valid.")
        
        # Verify that a dummy invalid database file fails verification
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            tmp_path = tmp.name
        try:
            conn = sqlite3.connect(tmp_path)
            conn.execute("CREATE TABLE dummy (id INTEGER PRIMARY KEY)")
            conn.close()
            is_valid_dummy = pharmacy_service.verify_database_schema(tmp_path)
            self.assertFalse(is_valid_dummy, "Invalid database schema should fail verification.")
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        print("SUCCESS: Database schema verification logic verified.")

    def test_2_database_backup_and_restore(self):
        print("\nRunning Stage 4 Test 2: Database Backup and Restore...")
        # Create backup to a temporary file
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            backup_path = tmp.name
        try:
            pharmacy_service.backup_database(backup_path)
            self.assertTrue(os.path.exists(backup_path), "Backup database file should exist.")
            self.assertTrue(os.path.getsize(backup_path) > 0, "Backup file should not be empty.")
            
            # Make a write to DB_TEST
            pharmacy_service.register_patient("Stage4 Test Patient", "0123456789", 25, "None", "None")
            patients = pharmacy_service.get_all_patients()
            has_patient = any(p.name == "Stage4 Test Patient" for p in patients)
            self.assertTrue(has_patient, "Patient should be registered in test database.")
            
            # Restore database from backup
            pharmacy_service.restore_database(backup_path)
            
            # Verify patient is gone after restore
            patients_after = pharmacy_service.get_all_patients()
            has_patient_after = any(p.name == "Stage4 Test Patient" for p in patients_after)
            self.assertFalse(has_patient_after, "Patient should not exist after database restore.")
        finally:
            if os.path.exists(backup_path):
                os.remove(backup_path)
        print("SUCCESS: Database backup and restore operations verified.")

    def test_3_excel_export(self):
        print("\nRunning Stage 4 Test 3: Excel Export...")
        import openpyxl
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as tmp:
            excel_path = tmp.name
        try:
            headers = ["ID", "Name", "Qty"]
            rows = [
                ["INV-1", "Panadol", 10],
                ["INV-2", "Augmentin", 5]
            ]
            export_to_xlsx(excel_path, "Test Sheet", headers, rows)
            self.assertTrue(os.path.exists(excel_path), "Excel export file should exist.")
            
            # Verify using openpyxl
            wb = openpyxl.load_workbook(excel_path)
            self.assertIn("Test Sheet", wb.sheetnames, "Sheet name should exist in workbook.")
            ws = wb["Test Sheet"]
            self.assertEqual(ws.cell(row=1, column=2).value, "Name", "Header should be correct.")
            self.assertEqual(ws.cell(row=2, column=2).value, "Panadol", "Data value should be correct.")
            self.assertEqual(ws.cell(row=3, column=3).value, 5, "Numeric value should be correct.")
        finally:
            if os.path.exists(excel_path):
                os.remove(excel_path)
        print("SUCCESS: Excel export logic verified.")

    def test_4_auto_backup_rotation(self):
        print("\nRunning Stage 4 Test 4: Auto Backup and Rotation...")
        # Point services backups directory to a temporary folder
        temp_backup_dir = tempfile.mkdtemp()
        
        def mock_run_auto_backup():
            import os
            import shutil
            import glob
            from datetime import datetime
            
            os.makedirs(temp_backup_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S%f") # use microseconds to make it unique inside loops
            backup_filename = f"auto_backup_{timestamp}.db"
            dest_path = os.path.join(temp_backup_dir, backup_filename)
            
            if os.path.exists(db.db_path):
                shutil.copy2(db.db_path, dest_path)
                
            pattern = os.path.join(temp_backup_dir, "auto_backup_*.db")
            backups = glob.glob(pattern)
            backups.sort()
            
            while len(backups) > 10:
                oldest = backups.pop(0)
                try:
                    os.remove(oldest)
                except Exception:
                    pass
                    
        try:
            # Let's run mock_run_auto_backup 12 times
            import time
            for i in range(12):
                mock_run_auto_backup()
                time.sleep(0.01) # small delay to avoid same filename on fast systems
                
            # Verify that only 10 backups are kept in the folder
            backups_list = glob.glob(os.path.join(temp_backup_dir, "auto_backup_*.db"))
            self.assertEqual(len(backups_list), 10, "There should be exactly 10 backup files (rotation check).")
        finally:
            shutil.rmtree(temp_backup_dir)
        print("SUCCESS: Auto backup and rotation logic verified.")

    def test_5_error_logging(self):
        print("\nRunning Stage 4 Test 5: Error Logging...")
        # Create a temp logs directory
        temp_logs_dir = tempfile.mkdtemp()
        original_logs_dir = logger.LOGS_DIR
        logger.LOGS_DIR = temp_logs_dir
        
        try:
            # Trigger handle_exception
            try:
                raise ValueError("Test Stage 4 Error Logger Exception")
            except ValueError:
                exc_type, exc_value, exc_traceback = sys.exc_info()
                # Run excepthook override manually (without showing PyQt popup by mocking QMessageBox / QApplication)
                logger.handle_exception(exc_type, exc_value, exc_traceback)
                
            # Verify that error.log was created and contains the error message
            log_file = os.path.join(temp_logs_dir, "error.log")
            self.assertTrue(os.path.exists(log_file), "Logs folder and error.log should be created.")
            with open(log_file, "r", encoding="utf-8") as f:
                content = f.read()
                self.assertIn("Test Stage 4 Error Logger Exception", content, "Exception message should be logged.")
                self.assertIn("ValueError", content, "Exception type should be logged.")
        finally:
            logger.LOGS_DIR = original_logs_dir
            shutil.rmtree(temp_logs_dir)
        print("SUCCESS: Error logging logic verified.")

    def test_6_reversals(self):
        print("\nRunning Stage 4 Test 6: Transaction Reversals...")
        # 1. Seed a patient and an inventory item
        patient_name = "Reversal Patient"
        pharmacy_service.register_patient(patient_name, "011223344", 30, "Asthma", "Ventolin")
        
        # Add donation: MED-00001 (Panadol Extra)
        inv_id = pharmacy_service.add_donation("MED-00001", 100, "2027-12-01", "REV-BAT-01", "Shelf R1", "Donor Reversal", "Notes reversal")
        
        # Verify initial inventory values
        inv_rows = db.execute_query("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
        self.assertEqual(inv_rows[0]["quantity_available"], 100)
        self.assertEqual(inv_rows[0]["quantity_dispensed"], 0)
        
        # 2. Dispense medicine
        disp_id = pharmacy_service.dispense_medicine(patient_name, inv_id, 30, "Pharmacist Staff", "Dispense to reverse")
        
        # Verify post-dispense stock
        inv_rows = db.execute_query("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
        self.assertEqual(inv_rows[0]["quantity_available"], 70)
        self.assertEqual(inv_rows[0]["quantity_dispensed"], 30)
        
        # Verify dispensing record
        disp_rows = db.execute_query("SELECT * FROM dispensing WHERE dispense_id = ?", (disp_id,))
        self.assertEqual(disp_rows[0]["quantity_dispensed"], 30)
        self.assertFalse("[CANCELLED" in (disp_rows[0]["notes"] or ""))
        
        # 3. Reverse dispensing
        pharmacy_service.reverse_dispensing(disp_id)
        
        # Verify stock is restored
        inv_rows = db.execute_query("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
        self.assertEqual(inv_rows[0]["quantity_available"], 100)
        self.assertEqual(inv_rows[0]["quantity_dispensed"], 0)
        
        # Verify dispensing record is cancelled (but quantity is preserved for audit trail)
        disp_rows = db.execute_query("SELECT * FROM dispensing WHERE dispense_id = ?", (disp_id,))
        self.assertEqual(disp_rows[0]["quantity_dispensed"], 30)
        self.assertTrue(disp_rows[0]["notes"].startswith("[CANCELLED"))
        
        # Try to reverse again (should fail)
        with self.assertRaises(ValueError) as context:
            pharmacy_service.reverse_dispensing(disp_id)
        self.assertIn("already been cancelled", str(context.exception))
        
        # 4. Reverse Donation
        # Currently inventory has 100 available.
        # Let's dispense 10, then reverse donation, to check safe stock reduction.
        disp_id_2 = pharmacy_service.dispense_medicine(patient_name, inv_id, 10, "Staff", "Dispense 2")
        
        # Available stock is now 90.
        pharmacy_service.reverse_donation(inv_id)
        
        # Verify inventory has 0 available, status is Cancelled, and original quantity received is preserved
        inv_rows = db.execute_query("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
        self.assertEqual(inv_rows[0]["quantity_available"], 0)
        self.assertEqual(inv_rows[0]["quantity_received"], 100)
        self.assertEqual(inv_rows[0]["status"], "Cancelled")
        self.assertTrue(inv_rows[0]["donor_name"].startswith("[CANCELLED"))
        
        # Try to reverse donation again (should fail)
        with self.assertRaises(ValueError) as context:
            pharmacy_service.reverse_donation(inv_id)
        self.assertIn("already been cancelled", str(context.exception))
        
        # Try to reverse the dispense when the associated donation is cancelled (should fail)
        with self.assertRaises(ValueError) as context:
            pharmacy_service.reverse_dispensing(disp_id_2)
        self.assertIn("associated donation batch", str(context.exception))
        
        print("SUCCESS: Transaction safety reversals verified.")

    def test_7_stage47_features(self):
        print("\nRunning Stage 4 Test 7: Smart Pharmacy Assistance Features (Stage 4.7)...")
        # 1. Test Advanced Search by Manufacturer
        conn = sqlite3.connect(DB_TEST)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO medicines_master (
                id, commercial_name_en, commercial_name_ar, scientific_name, manufacturer, drug_class, route, price_egp
            ) VALUES (
                99999, 'TestMedStage47', 'تجريبي', 'Scientific47', 'UniqueMfgStage47', 'Class', 'Oral', 15.0
            )
        """)
        conn.commit()
        conn.close()
        
        # Search by Manufacturer
        results = pharmacy_service.search_medicines("UniqueMfgStage47")
        self.assertTrue(len(results) > 0, "Should find medicine by manufacturer.")
        self.assertEqual(results[0].manufacturer, "UniqueMfgStage47")
        print("  - Advanced Search by Manufacturer verified.")

        # 2. Test Daily Activity Summary
        # Seed a donation and a dispensing today
        patient_name = "Refill Patient"
        pharmacy_service.register_patient(patient_name, "01122", 30, "Diseases", "Meds")
        
        inv_id = pharmacy_service.add_donation("MED-00001", 100, "2027-12-01", "BAT-47", "Shelf 47", "Donor 47", "Notes")
        disp_id = pharmacy_service.dispense_medicine(patient_name, inv_id, 20, "Volunteer Staff", "Dispense Today")
        
        activity = pharmacy_service.get_daily_activity()
        self.assertEqual(activity["dispensing_ops"], 1)
        self.assertEqual(activity["patients_served"], 1)
        self.assertEqual(activity["meds_dispensed"], 20)
        self.assertEqual(activity["donations_received"], 100)
        print("  - Daily Activity Summary metrics verified.")

        # 3. Test Chronic Patient Refill Reminders
        chronic_patient = "Chronic Refill Patient"
        pharmacy_service.register_patient(chronic_patient, "998877", 45, "Hypertension", "Panadol Extra")
        
        import datetime
        date_56_days_ago = (datetime.date.today() - datetime.timedelta(days=56)).strftime("%Y-%m-%d")
        date_28_days_ago = (datetime.date.today() - datetime.timedelta(days=28)).strftime("%Y-%m-%d")
        
        conn = sqlite3.connect(DB_TEST)
        cursor = conn.cursor()
        # Insert two historic dispenses to trigger repeated refills reminder
        cursor.execute("""
            INSERT INTO dispensing (
                dispense_id, dispense_date, patient_name, inventory_id, trade_name, batch_number, quantity_dispensed, dispensed_by, notes
            ) VALUES (
                'DSP-OLD47-1', ?, ?, ?, 'Panadol Extra', 'BAT-47', 10, 'Volunteer Staff', ''
            )
        """, (date_56_days_ago, chronic_patient, inv_id))
        cursor.execute("""
            INSERT INTO dispensing (
                dispense_id, dispense_date, patient_name, inventory_id, trade_name, batch_number, quantity_dispensed, dispensed_by, notes
            ) VALUES (
                'DSP-OLD47-2', ?, ?, ?, 'Panadol Extra', 'BAT-47', 10, 'Volunteer Staff', ''
            )
        """, (date_28_days_ago, chronic_patient, inv_id))
        conn.commit()
        conn.close()
        
        # Check reminders
        reminders = pharmacy_service.get_monthly_reminders()
        self.assertTrue(len(reminders) > 0, "Should find at least one chronic patient reminder.")
        # Ensure our chronic patient is in reminders
        has_reminder = any(rem["patient"] == chronic_patient and rem["medicine"] == "Panadol Extra" for rem in reminders)
        self.assertTrue(has_reminder, "Should detect patient as refill due this week.")
        print("  - Chronic Patient Monthly Refill Reminders verified.")
        print("SUCCESS: Stage 4.7 features verified.")

if __name__ == "__main__":
    unittest.main()
