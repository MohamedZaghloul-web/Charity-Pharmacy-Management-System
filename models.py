class Medicine:
    def __init__(self, med_id, name_en, name_ar, scientific, manufacturer, drug_class, route, price):
        self.id = med_id
        self.name_en = name_en or ""
        self.name_ar = name_ar or ""
        self.scientific = scientific or ""
        self.manufacturer = manufacturer or ""
        self.drug_class = drug_class or ""
        self.route = route or ""
        self.price = float(price) if price is not None else 0.0

    @staticmethod
    def from_row(row):
        # Maps integer ID (e.g. 1) to MED-00001
        med_num = int(row['id'])
        med_id = f"MED-{med_num:05d}"
        return Medicine(
            med_id=med_id,
            name_en=row['commercial_name_en'],
            name_ar=row['commercial_name_ar'],
            scientific=row['scientific_name'],
            manufacturer=row['manufacturer'],
            drug_class=row['drug_class'],
            route=row['route'],
            price=row['price_egp']
        )

class InventoryItem:
    def __init__(self, inv_id, med_id, trade_name, scientific, manufacturer, batch, expiry, qty_rec, qty_disp, qty_avail, shelf, donor, date_rec, status):
        self.inv_id = inv_id or ""
        self.med_id = med_id or ""
        self.trade_name = trade_name or ""
        self.scientific = scientific or ""
        self.manufacturer = manufacturer or ""
        self.batch = batch or ""
        self.expiry = expiry or ""
        self.qty_rec = int(qty_rec) if qty_rec is not None else 0
        self.qty_disp = int(qty_disp) if qty_disp is not None else 0
        self.qty_avail = int(qty_avail) if qty_avail is not None else 0
        self.shelf = shelf or ""
        self.donor = donor or ""
        self.date_rec = date_rec or ""
        self.status = status or ""

    @staticmethod
    def from_row(row):
        return InventoryItem(
            inv_id=row['inventory_id'],
            med_id=row['medicine_id'],
            trade_name=row['trade_name'],
            scientific=row['scientific_name'],
            manufacturer=row['manufacturer'],
            batch=row['batch_number'],
            expiry=row['expiry_date'],
            qty_rec=row['quantity_received'],
            qty_disp=row['quantity_dispensed'],
            qty_avail=row['quantity_available'],
            shelf=row['shelf_location'],
            donor=row['donor_name'],
            date_rec=row['donation_date'],
            status=row['status']
        )

class Patient:
    def __init__(self, pat_id, name, phone, age, diseases, meds):
        self.pat_id = pat_id or ""
        self.name = name or ""
        self.phone = phone or ""
        self.age = int(age) if age is not None and str(age).isdigit() else ""
        self.diseases = diseases or ""
        self.meds = meds or ""

    @staticmethod
    def from_row(row):
        return Patient(
            pat_id=row['patient_id'],
            name=row['patient_name'],
            phone=row['phone_number'],
            age=row['age'],
            diseases=row['chronic_diseases'],
            meds=row['monthly_medicines']
        )

class DispenseRecord:
    def __init__(self, disp_id, date, patient, inv_id, trade_name, batch, qty, disp_by, notes):
        self.disp_id = disp_id or ""
        self.date = date or ""
        self.patient = patient or ""
        self.inv_id = inv_id or ""
        self.trade_name = trade_name or ""
        self.batch = batch or ""
        self.qty = int(qty) if qty is not None else 0
        self.disp_by = disp_by or ""
        self.notes = notes or ""

    @staticmethod
    def from_row(row):
        return DispenseRecord(
            disp_id=row['dispense_id'],
            date=row['dispense_date'],
            patient=row['patient_name'],
            inv_id=row['inventory_id'],
            trade_name=row['trade_name'],
            batch=row['batch_number'],
            qty=row['quantity_dispensed'],
            disp_by=row['dispensed_by'],
            notes=row['notes']
        )
