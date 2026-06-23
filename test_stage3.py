import os
import shutil
import unittest
import sqlite3

# Import database and service modules
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import db
from services import pharmacy_service

DB_PROD = os.path.normpath(r"e:\الصيدليه\pharmacy.db")
DB_TEST = os.path.normpath(r"e:\الصيدليه\pharmacy_test.db")

class TestStage3(unittest.TestCase):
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
        db.db_path = DB_TEST
        
        # Seed test database with default values needed by testing methods
        conn = None
        try:
            conn = sqlite3.connect(DB_TEST)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM inventory")
            cursor.execute("DELETE FROM patients")
            cursor.execute("DELETE FROM dispensing")
            cursor.execute("""
                INSERT INTO inventory (
                    inventory_id, medicine_id, trade_name, scientific_name, manufacturer,
                    batch_number, expiry_date, quantity_received, quantity_dispensed,
                    quantity_available, shelf_location, donor_name, donation_date, status
                ) VALUES (
                    'INV-10001', 'MED-00001', 'Panadol Extra', 'Paracetamol + Caffeine', 'GlaxoSmithKline',
                    'B7712', '2027-12-01', 100, 5, 95, 'Shelf A-3', 'General Donor', '2026-06-20', 'Available'
                )
            """)
            cursor.execute("""
                INSERT INTO patients (
                    patient_id, patient_name, phone_number, age, chronic_diseases, monthly_medicines
                ) VALUES (
                    'PAT-1001', 'Ahmed Ali', '01012345678', 35, 'Hypertension', 'Panadol Extra'
                )
            """)
            conn.commit()
        finally:
            if conn:
                conn.close()

    def tearDown(self):
        # Remove the test database to clean up
        if os.path.exists(DB_TEST):
            try:
                os.remove(DB_TEST)
            except Exception:
                pass

    def test_1_add_donation(self):
        print("\nRunning Test 1: Add Donation...")
        # Add donation for MED-00001 (id 1)
        med_id = "MED-00001"
        qty = 50
        expiry = "2027-12-01"
        batch = "B-TEST-99"
        shelf = "Shelf Test-1"
        donor = "Test Donation Organization"
        notes = "Test donation record"

        inv_id = pharmacy_service.add_donation(med_id, qty, expiry, batch, shelf, donor, notes)
        
        # Assertions
        self.assertTrue(inv_id.startswith("INV-"), "Inventory ID should start with INV-")
        
        # Verify database row
        rows = db.execute_query("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
        self.assertEqual(len(rows), 1, "There should be exactly one matching inventory record.")
        
        item = rows[0]
        self.assertEqual(item["medicine_id"], med_id)
        self.assertEqual(item["quantity_received"], qty)
        self.assertEqual(item["quantity_available"], qty)
        self.assertEqual(item["quantity_dispensed"], 0)
        self.assertEqual(item["batch_number"], batch)
        self.assertEqual(item["shelf_location"], shelf)
        self.assertEqual(item["donor_name"], donor)
        self.assertEqual(item["status"], "Available")
        print(f"SUCCESS: Donation added. Inventory ID generated: {inv_id}")

    def test_2_dispense_medicine(self):
        print("\nRunning Test 2: Dispense Medicine...")
        # Target inventory item INV-10001 (already exists with 95 qty available)
        inv_id = "INV-10001"
        patient = "Ahmed Ali"
        qty_to_dispense = 10
        disp_by = "Tester Staff"
        notes = "Unit test dispense log"

        # Fetch initial state
        initial_rows = db.execute_query("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
        self.assertTrue(len(initial_rows) > 0, "Inventory item INV-10001 must exist.")
        init_qty_avail = initial_rows[0]["quantity_available"]
        init_qty_disp = initial_rows[0]["quantity_dispensed"]

        # Run dispense
        disp_id = pharmacy_service.dispense_medicine(patient, inv_id, qty_to_dispense, disp_by, notes)

        # Assertions
        self.assertTrue(disp_id.startswith("DSP-"), "Dispense ID should start with DSP-")

        # Verify inventory update
        updated_rows = db.execute_query("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
        updated_item = updated_rows[0]
        self.assertEqual(updated_item["quantity_available"], init_qty_avail - qty_to_dispense)
        self.assertEqual(updated_item["quantity_dispensed"], init_qty_disp + qty_to_dispense)

        # Verify dispensing log row
        log_rows = db.execute_query("SELECT * FROM dispensing WHERE dispense_id = ?", (disp_id,))
        self.assertEqual(len(log_rows), 1)
        log = log_rows[0]
        self.assertEqual(log["patient_name"], patient)
        self.assertEqual(log["inventory_id"], inv_id)
        self.assertEqual(log["quantity_dispensed"], qty_to_dispense)
        self.assertEqual(log["dispensed_by"], disp_by)
        print(f"SUCCESS: Dispensing completed. Dispense ID generated: {disp_id}")

    def test_3_low_stock_prevention(self):
        print("\nRunning Test 3: Low Stock/Negative Qty Prevention...")
        inv_id = "INV-10001"
        patient = "Ahmed Ali"
        disp_by = "Tester Staff"

        # Fetch current available stock
        initial_rows = db.execute_query("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
        qty_avail = initial_rows[0]["quantity_available"]

        # Try to dispense qty_avail + 10 (should fail)
        excessive_qty = qty_avail + 10
        
        with self.assertRaises(ValueError) as context:
            pharmacy_service.dispense_medicine(patient, inv_id, excessive_qty, disp_by, "Overdispense notes")
            
        self.assertIn("Insufficient stock", str(context.exception), "Should raise exception mentioning insufficient stock")

        # Verify that available stock did not change (transaction rollback verified)
        check_rows = db.execute_query("SELECT * FROM inventory WHERE inventory_id = ?", (inv_id,))
        self.assertEqual(check_rows[0]["quantity_available"], qty_avail, "Stock should remain unchanged after failed transaction.")
        print("SUCCESS: Negative stock blocked. Transaction rolled back successfully.")

    def test_4_patient_history_update(self):
        print("\nRunning Test 4: Patient History Updates...")
        patient_name = "Ahmed Ali"
        
        # Count initial logs for patient
        initial_history = pharmacy_service.get_patient_history(patient_name)
        initial_count = len(initial_history)

        # Run dispense
        pharmacy_service.dispense_medicine(patient_name, "INV-10001", 1, "Tester", "History update test")

        # Fetch updated logs
        updated_history = pharmacy_service.get_patient_history(patient_name)
        self.assertEqual(len(updated_history), initial_count + 1, "Patient history should have incremented by 1.")
        
        # Verify last record patient name
        self.assertEqual(updated_history[-1].patient, patient_name)
        print("SUCCESS: Patient history logs successfully updated.")

if __name__ == "__main__":
    unittest.main()
