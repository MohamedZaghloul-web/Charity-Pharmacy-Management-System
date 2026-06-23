import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox, QTextEdit,
    QDialog, QCheckBox, QMessageBox, QFrame, QGridLayout, QCompleter,
    QAbstractItemView, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QRectF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPainterPath
from services import pharmacy_service

# ==========================================
# 🗂️ SAMPLE DATASETS (IN-MEMORY STORAGE)
# ==========================================

SAMPLE_MEDICINES = [
    {
        "id": "MED-00001", "name_en": "Panadol Extra", "name_ar": "بنادول اكسترا",
        "scientific": "Paracetamol + Caffeine", "manufacturer": "GlaxoSmithKline",
        "drug_class": "Analgesic", "route": "Oral", "price": 25.0
    },
    {
        "id": "MED-00002", "name_en": "Concor 5mg", "name_ar": "كونكور ٥مجم",
        "scientific": "Bisoprolol Fumarate", "manufacturer": "Merck",
        "drug_class": "Beta-blocker", "route": "Oral", "price": 40.5
    },
    {
        "id": "MED-00003", "name_en": "Augmentin 1g", "name_ar": "أوجمنتين ١جم",
        "scientific": "Amoxicillin + Clavulanic acid", "manufacturer": "GSK",
        "drug_class": "Antibiotic", "route": "Oral", "price": 89.0
    },
    {
        "id": "MED-00004", "name_en": "Cataflam 50mg", "name_ar": "كاتافلام ٥٠مجم",
        "scientific": "Diclofenac Potassium", "manufacturer": "Novartis",
        "drug_class": "NSAID", "route": "Oral", "price": 33.0
    },
    {
        "id": "MED-00005", "name_en": "Gliavon 100mg", "name_ar": "جليافون ١٠٠مجم",
        "scientific": "Sitagliptin", "manufacturer": "Merck",
        "drug_class": "Antidiabetic", "route": "Oral", "price": 120.0
    },
    {
        "id": "MED-00006", "name_en": "Brufen 400mg", "name_ar": "بروفين ٤٠٠مجم",
        "scientific": "Ibuprofen", "manufacturer": "Abbott",
        "drug_class": "NSAID", "route": "Oral", "price": 19.5
    },
    {
        "id": "MED-00007", "name_en": "Lipitor 20mg", "name_ar": "ليبيتور ٢٠مجم",
        "scientific": "Atorvastatin", "manufacturer": "Pfizer",
        "drug_class": "Lipid-lowering", "route": "Oral", "price": 160.0
    },
    {
        "id": "MED-00008", "name_en": "Ventolin Inhaler", "name_ar": "فنتولين بخاخة",
        "scientific": "Salbutamol", "manufacturer": "GSK",
        "drug_class": "Bronchodilator", "route": "Inhalation", "price": 50.0
    },
    {
        "id": "MED-00009", "name_en": "Voltaren Gel", "name_ar": "فولتارين جيل",
        "scientific": "Diclofenac Sodium", "manufacturer": "Novartis",
        "drug_class": "Topical NSAID", "route": "Topical", "price": 28.0
    },
    {
        "id": "MED-00010", "name_en": "Zantac 150mg", "name_ar": "زانتك ١٥٠مجم",
        "scientific": "Ranitidine", "manufacturer": "GSK",
        "drug_class": "H2 Blocker", "route": "Oral", "price": 36.0
    }
]

SAMPLE_INVENTORY = [
    {
        "inv_id": "INV-10001", "med_id": "MED-00001", "trade_name": "Panadol Extra",
        "scientific": "Paracetamol + Caffeine", "manufacturer": "GlaxoSmithKline",
        "batch": "B7712", "expiry": "2027-12-01", "qty_rec": 100, "qty_disp": 10,
        "qty_avail": 90, "shelf": "Shelf A-3", "donor": "General Donor",
        "date_rec": "2026-06-20", "status": "Available"
    },
    {
        "inv_id": "INV-10002", "med_id": "MED-00002", "trade_name": "Concor 5mg",
        "scientific": "Bisoprolol Fumarate", "manufacturer": "Merck",
        "batch": "C9881", "expiry": "2026-09-01", "qty_rec": 50, "qty_disp": 0,
        "qty_avail": 50, "shelf": "Shelf B-2", "donor": "Rotary Club",
        "date_rec": "2026-06-21", "status": "Available"
    },
    {
        "inv_id": "INV-10003", "med_id": "MED-00003", "trade_name": "Augmentin 1g",
        "scientific": "Amoxicillin + Clavulanic acid", "manufacturer": "GSK",
        "batch": "A1092", "expiry": "2026-07-15", "qty_rec": 30, "qty_disp": 25,
        "qty_avail": 5, "shelf": "Shelf A-1", "donor": "Health Ministry",
        "date_rec": "2026-06-18", "status": "Low Stock"
    },
    {
        "inv_id": "INV-10004", "med_id": "MED-00004", "trade_name": "Cataflam 50mg",
        "scientific": "Diclofenac Potassium", "manufacturer": "Novartis",
        "batch": "D0012", "expiry": "2026-05-01", "qty_rec": 40, "qty_disp": 0,
        "qty_avail": 40, "shelf": "Shelf C-1", "donor": "Pharma Corp",
        "date_rec": "2026-06-10", "status": "Expired"
    },
    {
        "inv_id": "INV-10005", "med_id": "MED-00005", "trade_name": "Gliavon 100mg",
        "scientific": "Sitagliptin", "manufacturer": "Merck",
        "batch": "G3211", "expiry": "2026-08-20", "qty_rec": 25, "qty_disp": 0,
        "qty_avail": 25, "shelf": "Shelf B-5", "donor": "Red Crescent",
        "date_rec": "2026-06-15", "status": "Expiring Soon"
    }
]

SAMPLE_PATIENTS = [
    {
        "pat_id": "PAT-1001", "name": "Ahmed Aly", "phone": "01012345678",
        "age": 54, "diseases": "Hypertension, Diabetes", "meds": "Concor 5mg, Gliavon 100mg"
    },
    {
        "pat_id": "PAT-1002", "name": "Mona Hassan", "phone": "01287654321",
        "age": 62, "diseases": "Hypertension", "meds": "Concor 5mg"
    },
    {
        "pat_id": "PAT-1003", "name": "Sayed Ibrahim", "phone": "01599887766",
        "age": 45, "diseases": "None", "meds": "None"
    }
]

SAMPLE_DISPENSING = [
    {
        "disp_id": "DSP-10001", "date": "2026-06-20", "patient": "Ahmed Aly",
        "inv_id": "INV-10001", "trade_name": "Panadol Extra", "batch": "B7712",
        "qty": 10, "disp_by": "Volunteer Staff", "notes": "General analgesia"
    },
    {
        "disp_id": "DSP-10002", "date": "2026-06-21", "patient": "Mona Hassan",
        "inv_id": "INV-10003", "trade_name": "Augmentin 1g", "batch": "A1092",
        "qty": 25, "disp_by": "Pharmacist Ali", "notes": "Post-op prescription"
    }
]

# Helper to automatically update inventory status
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

# ==========================================
# 📊 CUSTOM PAINTER CHART WIDGETS
# ==========================================

class BarChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 200)
        self.data = {"Jan": 0, "Feb": 0, "Mar": 0, "Apr": 0, "May": 0, "Jun": 0}

    def paintEvent(self, event):
        painter = QPainter()
        if not painter.begin(self):
            return
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            
            # Background
            painter.fillRect(self.rect(), QColor("#1e293b"))
            
            width = self.width()
            height = self.height()
            padding = 40
            chart_h = height - 2 * padding
            chart_w = width - 2 * padding
            
            # Check if all values are zero
            all_zero = all(v == 0 for v in self.data.values()) if self.data else True
            
            # Find max value for scaling, default to 100 if empty
            raw_max = max(self.data.values()) if (self.data and not all_zero) else 100
            max_val = int(raw_max * 1.1)
            if max_val <= 0:
                max_val = 100
                
            # Draw axes
            pen = QPen(QColor("#475569"), 1)
            painter.setPen(pen)
            # Y axis
            painter.drawLine(padding, padding, padding, height - padding)
            # X axis
            painter.drawLine(padding, height - padding, width - padding, height - padding)
            
            # Draw horizontal gridlines (3 gridlines)
            for i in range(1, 4):
                val = int(max_val * (i / 3))
                y_pos = int(height - padding - (chart_h * (i / 3)))
                painter.setPen(QPen(QColor("#334155"), 1, Qt.PenStyle.DashLine))
                painter.drawLine(padding, y_pos, width - padding, y_pos)
                
                painter.setPen(QPen(QColor("#94a3b8"), 1))
                painter.drawText(5, y_pos + 5, str(val))
                
            # Draw columns or "No Data" message
            if all_zero:
                painter.setPen(QPen(QColor("#64748b"), 1))
                font = painter.font()
                font.setPointSize(10)
                font.setItalic(True)
                painter.setFont(font)
                painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No dispensing logs available")
            else:
                # Draw columns
                keys = list(self.data.keys())
                col_count = len(keys)
                col_w = int((chart_w / col_count) * 0.6)
                gap = int((chart_w / col_count) * 0.4)
                
                for idx, key in enumerate(keys):
                    val = self.data[key]
                    bar_h = int((val / max_val) * chart_h)
                    x_pos = padding + idx * (col_w + gap) + gap // 2
                    y_pos = height - padding - bar_h
                    
                    # Fill Bar
                    painter.fillRect(x_pos, y_pos, col_w, bar_h, QBrush(QColor("#3498db")))
                    
                    # Label
                    painter.setPen(QPen(QColor("#cbd5e1"), 1))
                    painter.drawText(x_pos, height - padding + 20, key)
                    
                    # Value on top of bar
                    painter.drawText(x_pos + 2, y_pos - 5, str(val))
        finally:
            painter.end()

class DoughnutChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(350, 200)
        self.data = {"Available": 0, "Low Stock": 0, "Expiring Soon": 0, "Expired": 0}
        self.colors = [QColor("#2ecc71"), QColor("#f39c12"), QColor("#d35400"), QColor("#c0392b")]

    def paintEvent(self, event):
        painter = QPainter()
        if not painter.begin(self):
            return
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            
            painter.fillRect(self.rect(), QColor("#1e293b"))
            
            total = sum(self.data.values())
            
            # Define chart bounding box
            size = min(self.width() // 2, self.height() - 40)
            chart_rect = QRectF(20, (self.height() - size) // 2, size, size)
            
            if total == 0:
                # Draw a placeholder circle
                painter.setPen(QPen(QColor("#334155"), 2, Qt.PenStyle.DashLine))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(chart_rect)
                
                # Draw central mask to make it a donut
                painter.setBrush(QBrush(QColor("#1e293b")))
                mask_size = int(size * 0.55)
                mask_rect = QRectF(
                    chart_rect.left() + (size - mask_size) / 2,
                    chart_rect.top() + (size - mask_size) / 2,
                    mask_size,
                    mask_size
                )
                painter.drawEllipse(mask_rect)
                
                # Draw "No Data Available" inside the donut
                painter.setPen(QPen(QColor("#64748b"), 1))
                font = painter.font()
                font.setPointSize(8)
                font.setItalic(True)
                painter.setFont(font)
                painter.drawText(mask_rect, Qt.AlignmentFlag.AlignCenter, "No stock")
                
                # Draw legends with 0 count
                legend_start_x = int(chart_rect.right() + 30)
                legend_start_y = int(chart_rect.top() + 10)
                
                keys = list(self.data.keys())
                for idx, key in enumerate(keys):
                    y = legend_start_y + idx * 30
                    painter.fillRect(legend_start_x, y, 14, 14, QBrush(self.colors[idx]))
                    painter.setPen(QPen(QColor("#64748b"), 1))
                    painter.drawText(legend_start_x + 22, y + 12, f"{key}: 0")
            else:
                start_angle = 90 * 16 # Qt angles are in 1/16th degrees
                
                keys = list(self.data.keys())
                for idx, key in enumerate(keys):
                    val = self.data[key]
                    span = int((val / total) * 360 * 16)
                    
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(QBrush(self.colors[idx]))
                    
                    # Draw segment arc
                    painter.drawPie(chart_rect, start_angle, -span)
                    
                    start_angle -= span
                    
                # Draw central mask to make it a donut
                painter.setBrush(QBrush(QColor("#1e293b")))
                mask_size = int(size * 0.55)
                mask_rect = QRectF(
                    chart_rect.left() + (size - mask_size) / 2,
                    chart_rect.top() + (size - mask_size) / 2,
                    mask_size,
                    mask_size
                )
                painter.drawEllipse(mask_rect)
                
                # Draw legends
                legend_start_x = int(chart_rect.right() + 30)
                legend_start_y = int(chart_rect.top() + 10)
                
                for idx, key in enumerate(keys):
                    val = self.data[key]
                    y = legend_start_y + idx * 30
                    
                    # Draw color square
                    painter.fillRect(legend_start_x, y, 14, 14, QBrush(self.colors[idx]))
                    
                    # Draw label
                    painter.setPen(QPen(QColor("#cbd5e1"), 1))
                    painter.drawText(legend_start_x + 22, y + 12, f"{key}: {val}")
        finally:
            painter.end()

# ==========================================
# 🏠 SCREEN: DASHBOARD
# ==========================================

class DashboardScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # TOP ROW: KPI CARDS
        self.kpi_layout = QGridLayout()
        self.kpi_layout.setSpacing(15)
        
        self.kpi_widgets = {}
        kpi_configs = [
            ("TOTAL MEDICINES", "0", 0, 0, "#34495e"),
            ("AVAILABLE STOCK", "0", 0, 1, "#27ae60"),
            ("LOW STOCK BATCHES", "0", 0, 2, "#e67e22"),
            ("EXPIRING SOON", "0", 1, 0, "#d35400"),
            ("EXPIRED BATCHES", "0", 1, 1, "#c0392b"),
            ("REGISTERED PATIENTS", "0", 1, 2, "#2980b9")
        ]
        
        for label, default, row, col, color in kpi_configs:
            card = QFrame()
            card.setStyleSheet(f"background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(15, 12, 15, 12)
            
            title_lbl = QLabel(label)
            title_lbl.setStyleSheet("color: #64748b; font-size: 8.5pt; font-weight: bold; border: none;")
            
            val_lbl = QLabel(default)
            val_lbl.setStyleSheet(f"color: {color}; font-size: 18pt; font-weight: bold; border: none;")
            
            card_layout.addWidget(title_lbl)
            card_layout.addWidget(val_lbl)
            
            self.kpi_layout.addWidget(card, row, col)
            self.kpi_widgets[label] = val_lbl
            
        layout.addLayout(self.kpi_layout)
        
        # BOTTOM ROW: CHARTS
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(20)
        
        # Column Chart card
        col_card = QFrame()
        col_card.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        col_layout = QVBoxLayout(col_card)
        col_title = QLabel("Monthly Dispensed Volume")
        col_title.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 11pt; border: none;")
        self.bar_chart = BarChartWidget()
        col_layout.addWidget(col_title)
        col_layout.addWidget(self.bar_chart)
        
        # Donut Chart card
        don_card = QFrame()
        don_card.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        don_layout = QVBoxLayout(don_card)
        don_title = QLabel("Inventory Status Distribution")
        don_title.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 11pt; border: none;")
        self.donut_chart = DoughnutChartWidget()
        don_layout.addWidget(don_title)
        don_layout.addWidget(self.donut_chart)
        
        charts_layout.addWidget(col_card, stretch=3)
        charts_layout.addWidget(don_card, stretch=2)
        
        layout.addLayout(charts_layout)
        
        # ADD ROW FOR DAILY ACTIVITY AND MONTHLY REFILS REMINDERS
        bottom_info_layout = QHBoxLayout()
        bottom_info_layout.setSpacing(20)
        
        # Daily Activity Summary Card
        activity_card = QFrame()
        activity_card.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        activity_layout = QVBoxLayout(activity_card)
        activity_layout.setContentsMargins(15, 12, 15, 12)
        activity_title = QLabel("Daily Activity Summary (Today)")
        activity_title.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 11pt; border: none;")
        activity_layout.addWidget(activity_title)
        
        self.lbl_activity_ops = QLabel("Total Dispensing Operations: 0")
        self.lbl_activity_ops.setStyleSheet("color: #94a3b8; border: none; font-size: 10pt;")
        self.lbl_activity_pats = QLabel("Patients Served: 0")
        self.lbl_activity_pats.setStyleSheet("color: #94a3b8; border: none; font-size: 10pt;")
        self.lbl_activity_meds = QLabel("Medicines Dispensed: 0")
        self.lbl_activity_meds.setStyleSheet("color: #94a3b8; border: none; font-size: 10pt;")
        self.lbl_activity_dons = QLabel("Donations Received: 0")
        self.lbl_activity_dons.setStyleSheet("color: #94a3b8; border: none; font-size: 10pt;")
        
        activity_layout.addWidget(self.lbl_activity_ops)
        activity_layout.addWidget(self.lbl_activity_pats)
        activity_layout.addWidget(self.lbl_activity_meds)
        activity_layout.addWidget(self.lbl_activity_dons)
        activity_layout.addStretch()
        
        # Monthly Reminders Card
        reminders_card = QFrame()
        reminders_card.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        reminders_layout = QVBoxLayout(reminders_card)
        reminders_layout.setContentsMargins(15, 12, 15, 12)
        reminders_title = QLabel("Patients Refills Due This Week (Chronics)")
        reminders_title.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 11pt; border: none;")
        reminders_layout.addWidget(reminders_title)
        
        self.reminders_table = QTableWidget()
        self.reminders_table.setColumnCount(3)
        self.reminders_table.setHorizontalHeaderLabels(["Patient Name", "Medicine", "Last Dispense Date"])
        self.reminders_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.reminders_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.reminders_table.setFixedHeight(120)
        reminders_layout.addWidget(self.reminders_table)
        
        bottom_info_layout.addWidget(activity_card, stretch=1)
        bottom_info_layout.addWidget(reminders_card, stretch=2)
        
        layout.addLayout(bottom_info_layout)
        
        self.refresh_data()

    def refresh_data(self):
        metrics = pharmacy_service.get_dashboard_metrics()
        
        self.kpi_widgets["TOTAL MEDICINES"].setText(str(metrics.get("total_medicines", 0)))
        self.kpi_widgets["AVAILABLE STOCK"].setText(str(metrics.get("available_stock", 0)))
        self.kpi_widgets["LOW STOCK BATCHES"].setText(str(metrics.get("low_stock", 0)))
        self.kpi_widgets["EXPIRING SOON"].setText(str(metrics.get("expiring_soon", 0)))
        self.kpi_widgets["EXPIRED BATCHES"].setText(str(metrics.get("expired", 0)))
        self.kpi_widgets["REGISTERED PATIENTS"].setText(str(metrics.get("patients", 0)))
        
        # Update Donut Chart data
        self.donut_chart.data = {
            "Available": metrics.get("available_batches", 0),
            "Low Stock": metrics.get("low_stock", 0),
            "Expiring Soon": metrics.get("expiring_soon", 0),
            "Expired": metrics.get("expired", 0)
        }
        self.donut_chart.update()
        
        # Calculate monthly dispensing
        monthly_disp = {"Jan": 0, "Feb": 0, "Mar": 0, "Apr": 0, "May": 0, "Jun": 0}
        disp_logs = pharmacy_service.get_dispensing_log()
        for log in disp_logs:
            try:
                date_obj = datetime.datetime.strptime(log.date, "%Y-%m-%d")
                month_name = date_obj.strftime("%b")
                if month_name in monthly_disp:
                    monthly_disp[month_name] += log.qty
            except Exception:
                pass
        self.bar_chart.data = monthly_disp
        self.bar_chart.update()
        
        # Update Daily Activity
        activity = pharmacy_service.get_daily_activity()
        self.lbl_activity_ops.setText(f"Total Dispensing Operations: {activity['dispensing_ops']}")
        self.lbl_activity_pats.setText(f"Patients Served: {activity['patients_served']}")
        self.lbl_activity_meds.setText(f"Medicines Dispensed: {activity['meds_dispensed']} units")
        self.lbl_activity_dons.setText(f"Donations Received Today: {activity['donations_received']} units")
        
        # Update Reminders Table
        self.reminders_table.setRowCount(0)
        reminders = pharmacy_service.get_monthly_reminders()
        for rem in reminders:
            row = self.reminders_table.rowCount()
            self.reminders_table.insertRow(row)
            self.reminders_table.setItem(row, 0, QTableWidgetItem(rem["patient"]))
            self.reminders_table.setItem(row, 1, QTableWidgetItem(rem["medicine"]))
            self.reminders_table.setItem(row, 2, QTableWidgetItem(rem["last_dispense_date"]))

# ==========================================
# 🔍 SCREEN: MEDICINES SEARCH
# ==========================================

class MedicinesSearchScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Search Box
        search_layout = QHBoxLayout()
        search_lbl = QLabel("Search Master Database (type Trade Name or Scientific Name):")
        search_lbl.setStyleSheet("color: #cbd5e1; font-weight: bold;")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Type name...")
        self.search_input.textChanged.connect(self.filter_data)
        
        self.btn_export = QPushButton("📊 Export to Excel")
        self.btn_export.setObjectName("SecondaryButton")
        self.btn_export.clicked.connect(self.export_to_excel)
        
        search_layout.addWidget(search_lbl)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.btn_export)
        layout.addLayout(search_layout)
        
        # Table View
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Medicine ID", "English Trade Name", "Arabic Trade Name", 
            "Scientific Name", "Manufacturer", "Drug Class", "Route", "Price (EGP)"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.itemSelectionChanged.connect(self.medicine_selected)
        layout.addWidget(self.table)
        
        # Bottom Panel: Stock Status & Alternative Suggestions
        self.bottom_panel = QFrame()
        self.bottom_panel.setFrameShape(QFrame.Shape.StyledPanel)
        self.bottom_panel.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        bottom_layout = QVBoxLayout(self.bottom_panel)
        bottom_layout.setContentsMargins(15, 10, 15, 10)
        bottom_layout.setSpacing(8)
        
        self.lbl_stock_status = QLabel("Select a medicine to view stock status and alternative suggestions.")
        self.lbl_stock_status.setStyleSheet("color: #cbd5e1; font-weight: bold; border: none;")
        self.lbl_stock_status.setWordWrap(True)
        bottom_layout.addWidget(self.lbl_stock_status)
        
        self.alternatives_table = QTableWidget()
        self.alternatives_table.setColumnCount(5)
        self.alternatives_table.setHorizontalHeaderLabels([
            "Alternative Brand", "Batch Number", "Expiry Date", "Available Qty", "Manufacturer"
        ])
        self.alternatives_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.alternatives_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.alternatives_table.setFixedHeight(100)
        bottom_layout.addWidget(self.alternatives_table)
        
        layout.addWidget(self.bottom_panel)
        
        self.refresh_data()

    def refresh_data(self):
        self.filter_data(self.search_input.text())
        self.lbl_stock_status.setText("Select a medicine to view stock status and alternative suggestions.")
        self.alternatives_table.setRowCount(0)

    def medicine_selected(self):
        selected_ranges = self.table.selectedRanges()
        if not selected_ranges:
            self.lbl_stock_status.setText("Select a medicine to view stock status and alternative suggestions.")
            self.alternatives_table.setRowCount(0)
            return
            
        row = selected_ranges[0].topRow()
        med_id = self.table.item(row, 0).text()
        trade_name = self.table.item(row, 1).text()
        scientific_name = self.table.item(row, 3).text()
        
        # Check stock of this medicine in inventory
        active_stock = pharmacy_service.get_active_stock()
        
        # Total available stock for this specific medicine
        med_stock = [item for item in active_stock if item.med_id == med_id]
        total_avail = sum(item.qty_avail for item in med_stock)
        
        # Check if unavailable or low stock
        is_low_or_unavailable = total_avail <= 10
        
        if total_avail == 0:
            status_text = f"❌ Stock Status for '{trade_name}': OUT OF STOCK."
        elif total_avail <= 10:
            status_text = f"⚠️ Stock Status for '{trade_name}': LOW STOCK ({total_avail} units available)."
        else:
            status_text = f"✅ Stock Status for '{trade_name}': AVAILABLE ({total_avail} units available)."
            
        self.alternatives_table.setRowCount(0)
        
        if is_low_or_unavailable and scientific_name:
            # Find alternatives (same active ingredient, excluding the current medicine)
            alternatives = [
                item for item in active_stock 
                if item.scientific.lower() == scientific_name.lower() and item.med_id != med_id
            ]
            
            if alternatives:
                status_text += " Showing alternative brands in stock with same active ingredient:"
                for item in alternatives:
                    r = self.alternatives_table.rowCount()
                    self.alternatives_table.insertRow(r)
                    self.alternatives_table.setItem(r, 0, QTableWidgetItem(item.trade_name))
                    self.alternatives_table.setItem(r, 1, QTableWidgetItem(item.batch))
                    self.alternatives_table.setItem(r, 2, QTableWidgetItem(item.expiry))
                    self.alternatives_table.setItem(r, 3, QTableWidgetItem(str(item.qty_avail)))
                    self.alternatives_table.setItem(r, 4, QTableWidgetItem(item.manufacturer))
            else:
                status_text += " No alternative brands with the same active ingredient are currently in stock."
                
        self.lbl_stock_status.setText(status_text)

    def filter_data(self, text):
        self.table.setRowCount(0)
        meds = pharmacy_service.search_medicines(text)
        for med in meds:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            self.table.setItem(row, 0, QTableWidgetItem(med.id))
            self.table.setItem(row, 1, QTableWidgetItem(med.name_en))
            self.table.setItem(row, 2, QTableWidgetItem(med.name_ar))
            self.table.setItem(row, 3, QTableWidgetItem(med.scientific))
            self.table.setItem(row, 4, QTableWidgetItem(med.manufacturer))
            self.table.setItem(row, 5, QTableWidgetItem(med.drug_class))
            self.table.setItem(row, 6, QTableWidgetItem(med.route))
            self.table.setItem(row, 7, QTableWidgetItem(f"{med.price:.2f} EGP"))

    def export_to_excel(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Master Medicine List", "medicines_list.xlsx", "Excel Files (*.xlsx)"
        )
        if file_path:
            try:
                from excel_exporter import export_to_xlsx
                meds = pharmacy_service.search_medicines(self.search_input.text())
                headers = [
                    "Medicine ID", "English Trade Name", "Arabic Trade Name", 
                    "Scientific Name", "Manufacturer", "Drug Class", "Route", "Price (EGP)"
                ]
                rows = [
                    [med.id, med.name_en, med.name_ar, med.scientific, med.manufacturer, med.drug_class, med.route, med.price]
                    for med in meds
                ]
                export_to_xlsx(file_path, "Medicines List", headers, rows)
                QMessageBox.information(self, "Success", f"Data exported successfully to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export data: {str(e)}")

# ==========================================
# 📦 SCREEN: INVENTORY STOCK
# ==========================================

class InventoryScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header Info
        header_layout = QHBoxLayout()
        info_lbl = QLabel("Donated Medicines Inventory Stock Ledger:")
        info_lbl.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 11pt;")
        
        self.btn_reverse = QPushButton("↩️ Reverse Donation")
        self.btn_reverse.setObjectName("SecondaryButton")
        self.btn_reverse.clicked.connect(self.reverse_selected)
        
        self.btn_export = QPushButton("📊 Export to Excel")
        self.btn_export.setObjectName("SecondaryButton")
        self.btn_export.clicked.connect(self.export_to_excel)
        
        header_layout.addWidget(info_lbl)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_reverse)
        header_layout.addWidget(self.btn_export)
        layout.addLayout(header_layout)
        
        # Table view
        self.table = QTableWidget()
        self.table.setColumnCount(11)
        self.table.setHorizontalHeaderLabels([
            "Inventory ID", "Trade Name", "Scientific Name", "Batch Number", 
            "Expiry Date", "Qty Received", "Qty Dispensed", "Qty Available", 
            "Shelf Location", "Donor Name", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        
        self.refresh_data()

    def reverse_selected(self):
        selected_ranges = self.table.selectedRanges()
        if not selected_ranges:
            QMessageBox.warning(self, "Warning", "Please select an inventory item to reverse.")
            return
            
        row = selected_ranges[0].topRow()
        inv_id_item = self.table.item(row, 0)
        if not inv_id_item:
            return
            
        inv_id = inv_id_item.text()
        
        # Confirmation dialog
        reply = QMessageBox.question(
            self, "Confirmation", 
            "Are you sure you want to reverse this action?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                pharmacy_service.reverse_donation(inv_id)
                QMessageBox.information(self, "Success", "Donation successfully reversed.")
                self.refresh_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to reverse donation:\n{str(e)}")

    def refresh_data(self):
        self.table.setRowCount(0)
        inventory_items = pharmacy_service.get_inventory()
        for b in inventory_items:
            # Re-evaluate status
            if b.status != 'Cancelled':
                b.status = get_inventory_status(b.qty_avail, b.expiry)
            
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            self.table.setItem(row, 0, QTableWidgetItem(b.inv_id))
            self.table.setItem(row, 1, QTableWidgetItem(b.trade_name))
            self.table.setItem(row, 2, QTableWidgetItem(b.scientific))
            self.table.setItem(row, 3, QTableWidgetItem(b.batch))
            self.table.setItem(row, 4, QTableWidgetItem(b.expiry))
            self.table.setItem(row, 5, QTableWidgetItem(str(b.qty_rec)))
            self.table.setItem(row, 6, QTableWidgetItem(str(b.qty_disp)))
            self.table.setItem(row, 7, QTableWidgetItem(str(b.qty_avail)))
            self.table.setItem(row, 8, QTableWidgetItem(b.shelf))
            self.table.setItem(row, 9, QTableWidgetItem(b.donor))
            
            # Set status with color code
            status_item = QTableWidgetItem(b.status)
            if b.status == "Cancelled":
                status_item.setForeground(QColor("#64748b")) # Slate Grey
            elif b.status == "Expired" or b.status == "Out of Stock":
                status_item.setForeground(QColor("#ef4444")) # Crimson
            elif b.status == "Expiring Soon":
                status_item.setForeground(QColor("#f97316")) # Orange
            elif b.status == "Low Stock":
                status_item.setForeground(QColor("#f59e0b")) # Yellow
            else:
                status_item.setForeground(QColor("#10b981")) # Green
            self.table.setItem(row, 10, status_item)

    def export_to_excel(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Inventory Stock", "inventory_stock.xlsx", "Excel Files (*.xlsx)"
        )
        if file_path:
            try:
                from excel_exporter import export_to_xlsx
                inventory_items = pharmacy_service.get_inventory()
                headers = [
                    "Inventory ID", "Trade Name", "Scientific Name", "Batch Number", 
                    "Expiry Date", "Qty Received", "Qty Dispensed", "Qty Available", 
                    "Shelf Location", "Donor Name", "Status"
                ]
                rows = [
                    [
                        b.inv_id, b.trade_name, b.scientific, b.batch, b.expiry,
                        b.qty_rec, b.qty_disp, b.qty_avail, b.shelf, b.donor,
                        b.status if b.status == 'Cancelled' else pharmacy_service.get_inventory_status(b.qty_avail, b.expiry)
                    ]
                    for b in inventory_items
                ]
                export_to_xlsx(file_path, "Inventory", headers, rows)
                QMessageBox.information(self, "Success", f"Data exported successfully to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export data: {str(e)}")

# ==========================================
# 👥 SCREEN: PATIENTS REGISTRY
# ==========================================

class PatientsScreen(QWidget):
    register_patient_clicked = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Left Panel: Patients Table
        left_panel = QFrame()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        lbl_pats_layout = QHBoxLayout()
        lbl_pats = QLabel("Registered Patients:")
        lbl_pats.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 11pt;")
        
        self.btn_export = QPushButton("📊 Export to Excel")
        self.btn_export.setObjectName("SecondaryButton")
        self.btn_export.clicked.connect(self.export_to_excel)
        
        lbl_pats_layout.addWidget(lbl_pats)
        lbl_pats_layout.addStretch()
        lbl_pats_layout.addWidget(self.btn_export)
        
        self.pat_table = QTableWidget()
        self.pat_table.setColumnCount(6)
        self.pat_table.setHorizontalHeaderLabels([
            "Patient ID", "Patient Name", "Phone Number", 
            "Age", "Chronic Diseases", "Monthly Medicines"
        ])
        self.pat_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.pat_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.pat_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.pat_table.itemSelectionChanged.connect(self.patient_selected)
        
        left_layout.addLayout(lbl_pats_layout)
        left_layout.addWidget(self.pat_table)
        
        layout.addWidget(left_panel, stretch=2)
        
        # Right Panel: Patient History Ledger
        right_panel = QFrame()
        right_panel.setFrameShape(QFrame.Shape.StyledPanel)
        right_panel.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(15, 15, 15, 15)
        
        lbl_hist = QLabel("Selected Patient Dispensing History:")
        lbl_hist.setStyleSheet("color: #f8fafc; font-weight: bold; border: none;")
        self.lbl_selected_pat = QLabel("Patient: [Select a patient]")
        self.lbl_selected_pat.setStyleSheet("color: #3b82f6; font-weight: bold; font-size: 11pt; border: none;")
        
        self.hist_table = QTableWidget()
        self.hist_table.setColumnCount(5)
        self.hist_table.setHorizontalHeaderLabels([
            "Dispense ID", "Date", "Medicine Name", "Qty", "Dispensed By"
        ])
        self.hist_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.hist_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        right_layout.addWidget(lbl_hist)
        right_layout.addWidget(self.lbl_selected_pat)
        right_layout.addWidget(self.hist_table)
        
        layout.addWidget(right_panel, stretch=1)
        
        self.refresh_data()

    def refresh_data(self):
        self.pat_table.setRowCount(0)
        patients = pharmacy_service.get_all_patients()
        for p in patients:
            row = self.pat_table.rowCount()
            self.pat_table.insertRow(row)
            
            self.pat_table.setItem(row, 0, QTableWidgetItem(p.pat_id))
            self.pat_table.setItem(row, 1, QTableWidgetItem(p.name))
            self.pat_table.setItem(row, 2, QTableWidgetItem(p.phone))
            self.pat_table.setItem(row, 3, QTableWidgetItem(str(p.age)))
            self.pat_table.setItem(row, 4, QTableWidgetItem(p.diseases))
            self.pat_table.setItem(row, 5, QTableWidgetItem(p.meds))
            
        self.lbl_selected_pat.setText("Patient: [Select a patient]")
        self.hist_table.setRowCount(0)

    def patient_selected(self):
        selected_ranges = self.pat_table.selectedRanges()
        if not selected_ranges:
            return
        row = selected_ranges[0].topRow()
        pat_name = self.pat_table.item(row, 1).text()
        
        self.lbl_selected_pat.setText(f"Patient: {pat_name}")
        self.hist_table.setRowCount(0)
        
        history = pharmacy_service.get_patient_history(pat_name)
        for log in history:
            h_row = self.hist_table.rowCount()
            self.hist_table.insertRow(h_row)
            
            is_cancelled = log.notes and log.notes.startswith("[CANCELLED")
            
            cols = [log.disp_id, log.date, log.trade_name, str(log.qty), log.disp_by]
            for col_idx, val in enumerate(cols):
                item = QTableWidgetItem(val)
                if is_cancelled:
                    item.setForeground(QColor("#64748b")) # Slate Grey for Cancelled
                self.hist_table.setItem(h_row, col_idx, item)

    def export_to_excel(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Patients Registry", "patients_registry.xlsx", "Excel Files (*.xlsx)"
        )
        if file_path:
            try:
                from excel_exporter import export_to_xlsx
                patients = pharmacy_service.get_all_patients()
                headers = [
                    "Patient ID", "Patient Name", "Phone Number", 
                    "Age", "Chronic Diseases", "Monthly Medicines"
                ]
                rows = [
                    [p.pat_id, p.name, p.phone, p.age, p.diseases, p.meds]
                    for p in patients
                ]
                export_to_xlsx(file_path, "Patients Registry", headers, rows)
                QMessageBox.information(self, "Success", f"Data exported successfully to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export data: {str(e)}")

# ==========================================
# 📋 SCREEN: DISPENSING LOG
# ==========================================

class DispensingScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        header_layout = QHBoxLayout()
        info_lbl = QLabel("Complete Historical Log of Dispensed Medicines:")
        info_lbl.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 11pt;")
        
        self.btn_reverse = QPushButton("↩️ Cancel/Reverse Action")
        self.btn_reverse.setObjectName("SecondaryButton")
        self.btn_reverse.clicked.connect(self.reverse_selected)
        
        self.btn_export = QPushButton("📊 Export to Excel")
        self.btn_export.setObjectName("SecondaryButton")
        self.btn_export.clicked.connect(self.export_to_excel)
        
        header_layout.addWidget(info_lbl)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_reverse)
        header_layout.addWidget(self.btn_export)
        layout.addLayout(header_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Dispense ID", "Dispense Date", "Patient Name", "Inventory ID", 
            "Trade Name", "Batch Number", "Quantity Dispensed", "Dispensed By", "Notes"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

    def reverse_selected(self):
        selected_ranges = self.table.selectedRanges()
        if not selected_ranges:
            QMessageBox.warning(self, "Warning", "Please select a dispensing transaction to reverse.")
            return
            
        row = selected_ranges[0].topRow()
        disp_id_item = self.table.item(row, 0)
        if not disp_id_item:
            return
            
        disp_id = disp_id_item.text()
        
        # Confirmation dialog
        reply = QMessageBox.question(
            self, "Confirmation", 
            "Are you sure you want to reverse this action?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                pharmacy_service.reverse_dispensing(disp_id)
                QMessageBox.information(self, "Success", "Dispensing transaction successfully reversed.")
                self.refresh_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to reverse transaction:\n{str(e)}")

    def export_to_excel(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Dispensing Log", "dispensing_history.xlsx", "Excel Files (*.xlsx)"
        )
        if file_path:
            try:
                from excel_exporter import export_to_xlsx
                logs = pharmacy_service.get_dispensing_log()
                headers = [
                    "Dispense ID", "Dispense Date", "Patient Name", "Inventory ID", 
                    "Trade Name", "Batch Number", "Quantity Dispensed", "Dispensed By", "Notes"
                ]
                rows = [
                    [log.disp_id, log.date, log.patient, log.inv_id, log.trade_name, log.batch, log.qty, log.disp_by, log.notes]
                    for log in logs
                ]
                export_to_xlsx(file_path, "Dispensing History", headers, rows)
                QMessageBox.information(self, "Success", f"Data exported successfully to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export data: {str(e)}")
        
        self.refresh_data()

    def refresh_data(self):
        self.table.setRowCount(0)
        logs = pharmacy_service.get_dispensing_log()
        for log in logs:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            is_cancelled = log.notes and log.notes.startswith("[CANCELLED")
            
            cols = [
                log.disp_id, log.date, log.patient, log.inv_id,
                log.trade_name, log.batch, str(log.qty), log.disp_by, log.notes
            ]
            for col_idx, val in enumerate(cols):
                item = QTableWidgetItem(val)
                if is_cancelled:
                    item.setForeground(QColor("#64748b")) # Slate Grey for Cancelled
                self.table.setItem(row, col_idx, item)

# ==========================================
# ➕ SCREEN: ADD DONATION FORM
# ==========================================

class AddDonationScreen(QWidget):
    donation_saved = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Left Panel: Medicine Autocomplete List
        left_panel = QFrame()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        lbl_search = QLabel("Search Master Medicine List:")
        lbl_search.setStyleSheet("color: #cbd5e1; font-weight: bold;")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Type english or arabic trade name...")
        self.search_input.textChanged.connect(self.filter_meds)
        
        self.meds_list = QTableWidget()
        self.meds_list.setColumnCount(4)
        self.meds_list.setHorizontalHeaderLabels([
            "ID", "Trade Name (EN)", "Generic Name", "Manufacturer"
        ])
        self.meds_list.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.meds_list.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.meds_list.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.meds_list.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.meds_list.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.meds_list.itemSelectionChanged.connect(self.medicine_selected)
        self.meds_list.itemActivated.connect(self.medicine_activated)
        
        left_layout.addWidget(lbl_search)
        left_layout.addWidget(self.search_input)
        left_layout.addWidget(self.meds_list)
        
        layout.addWidget(left_panel, stretch=3)
        
        # Right Panel: Input Details Form
        right_panel = QFrame()
        right_panel.setFrameShape(QFrame.Shape.StyledPanel)
        right_panel.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(20, 20, 20, 20)
        right_layout.setSpacing(12)
        
        # Title
        form_title = QLabel("Record Donation Details:")
        form_title.setStyleSheet("color: #ffffff; font-weight: bold; font-size: 11pt; border: none;")
        right_layout.addWidget(form_title)
        
        # Form grid
        form_grid = QGridLayout()
        form_grid.setSpacing(10)
        
        lbl_med = QLabel("Selected Medicine:")
        lbl_med.setStyleSheet("color: #cbd5e1; border: none;")
        self.lbl_selected_med = QLabel("[None Selected]")
        self.lbl_selected_med.setStyleSheet("color: #3b82f6; font-weight: bold; border: none;")
        
        lbl_qty = QLabel("Quantity (Units):")
        lbl_qty.setStyleSheet("color: #cbd5e1; border: none;")
        self.txt_qty = QLineEdit()
        
        lbl_expiry = QLabel("Expiry (Day-Month-Year):")
        lbl_expiry.setStyleSheet("color: #cbd5e1; border: none;")
        
        expiry_layout = QHBoxLayout()
        expiry_layout.setSpacing(5)
        
        self.txt_expiry_day = QLineEdit()
        self.txt_expiry_day.setPlaceholderText("DD")
        self.txt_expiry_day.setMaxLength(2)
        
        lbl_sep1 = QLabel("-")
        lbl_sep1.setStyleSheet("color: #cbd5e1; border: none;")
        
        self.txt_expiry_month = QLineEdit()
        self.txt_expiry_month.setPlaceholderText("MM")
        self.txt_expiry_month.setMaxLength(2)
        
        lbl_sep2 = QLabel("-")
        lbl_sep2.setStyleSheet("color: #cbd5e1; border: none;")
        
        self.txt_expiry_year = QLineEdit()
        self.txt_expiry_year.setPlaceholderText("YYYY")
        self.txt_expiry_year.setMaxLength(4)
        
        expiry_layout.addWidget(self.txt_expiry_day)
        expiry_layout.addWidget(lbl_sep1)
        expiry_layout.addWidget(self.txt_expiry_month)
        expiry_layout.addWidget(lbl_sep2)
        expiry_layout.addWidget(self.txt_expiry_year)
        
        lbl_batch = QLabel("Batch Number:")
        lbl_batch.setStyleSheet("color: #cbd5e1; border: none;")
        self.txt_batch = QLineEdit()
        self.txt_batch.setPlaceholderText("Optional (Auto-generated if empty)")
        
        lbl_shelf = QLabel("Shelf Location:")
        lbl_shelf.setStyleSheet("color: #cbd5e1; border: none;")
        self.txt_shelf = QLineEdit()
        
        lbl_donor = QLabel("Donor Name:")
        lbl_donor.setStyleSheet("color: #cbd5e1; border: none;")
        self.txt_donor = QLineEdit()
        self.txt_donor.setText("General Donor")
        
        lbl_notes = QLabel("Notes:")
        lbl_notes.setStyleSheet("color: #cbd5e1; border: none;")
        self.txt_notes = QTextEdit()
        self.txt_notes.setMaximumHeight(60)
        
        form_grid.addWidget(lbl_med, 0, 0)
        form_grid.addWidget(self.lbl_selected_med, 0, 1)
        form_grid.addWidget(lbl_qty, 1, 0)
        form_grid.addWidget(self.txt_qty, 1, 1)
        form_grid.addWidget(lbl_expiry, 2, 0)
        form_grid.addLayout(expiry_layout, 2, 1)
        form_grid.addWidget(lbl_batch, 3, 0)
        form_grid.addWidget(self.txt_batch, 3, 1)
        form_grid.addWidget(lbl_shelf, 4, 0)
        form_grid.addWidget(self.txt_shelf, 4, 1)
        form_grid.addWidget(lbl_donor, 5, 0)
        form_grid.addWidget(self.txt_donor, 5, 1)
        form_grid.addWidget(lbl_notes, 6, 0)
        form_grid.addWidget(self.txt_notes, 6, 1)
        
        right_layout.addLayout(form_grid)
        
        # Setup focus flow on Add Donation Form
        self.txt_qty.returnPressed.connect(self.txt_expiry_day.setFocus)
        self.txt_expiry_day.returnPressed.connect(self.txt_expiry_month.setFocus)
        self.txt_expiry_month.returnPressed.connect(self.txt_expiry_year.setFocus)
        self.txt_expiry_year.returnPressed.connect(self.txt_batch.setFocus)
        self.txt_batch.returnPressed.connect(self.txt_shelf.setFocus)
        self.txt_shelf.returnPressed.connect(self.txt_donor.setFocus)
        self.txt_donor.returnPressed.connect(self.txt_notes.setFocus)
        
        # Save / Cancel Buttons
        btns_layout = QHBoxLayout()
        btn_save = QPushButton("Save Donation")
        btn_save.setObjectName("ActionButton")
        btn_save.clicked.connect(self.save_donation)
        
        btn_cancel = QPushButton("Clear")
        btn_cancel.setObjectName("SecondaryButton")
        btn_cancel.clicked.connect(self.clear_form)
        
        btns_layout.addWidget(btn_save)
        btns_layout.addWidget(btn_cancel)
        right_layout.addLayout(btns_layout)
        
        layout.addWidget(right_panel, stretch=2)
        
        self.selected_med_id = None
        self.search_input.installEventFilter(self)
        self.refresh_data()

    def refresh_data(self):
        self.filter_meds(self.search_input.text())
        self.clear_form()
        self.search_input.setFocus()

    def filter_meds(self, text):
        self.meds_list.setRowCount(0)
        meds = pharmacy_service.search_medicines(text)
        for med in meds:
            row = self.meds_list.rowCount()
            self.meds_list.insertRow(row)
            
            self.meds_list.setItem(row, 0, QTableWidgetItem(med.id))
            self.meds_list.setItem(row, 1, QTableWidgetItem(med.name_en))
            self.meds_list.setItem(row, 2, QTableWidgetItem(med.scientific))
            self.meds_list.setItem(row, 3, QTableWidgetItem(med.manufacturer))

    def medicine_selected(self):
        selected_ranges = self.meds_list.selectedRanges()
        if not selected_ranges:
            self.lbl_selected_med.setText("[None Selected]")
            self.selected_med_id = None
            return
        row = selected_ranges[0].topRow()
        self.selected_med_id = self.meds_list.item(row, 0).text()
        med_name = self.meds_list.item(row, 1).text()
        self.lbl_selected_med.setText(f"{med_name} ({self.selected_med_id})")

    def medicine_activated(self, item):
        self.txt_qty.setFocus()
        self.txt_qty.selectAll()

    def eventFilter(self, obj, event):
        if hasattr(self, 'search_input') and obj == self.search_input and event.type() == event.Type.KeyPress:
            if event.key() == Qt.Key.Key_Down:
                if self.meds_list.rowCount() > 0:
                    self.meds_list.setFocus()
                    self.meds_list.setCurrentCell(0, 0)
                    return True
        return super().eventFilter(obj, event)

    def clear_form(self):
        self.lbl_selected_med.setText("[None Selected]")
        self.selected_med_id = None
        self.txt_qty.clear()
        self.txt_expiry_day.clear()
        self.txt_expiry_month.clear()
        self.txt_expiry_year.clear()
        self.txt_batch.clear()
        self.txt_shelf.clear()
        self.txt_donor.setText("General Donor")
        self.txt_notes.clear()
        self.meds_list.clearSelection()

    def save_donation(self):
        if not self.selected_med_id:
            QMessageBox.warning(self, "Validation Error", "Please select a medicine from the left list first.")
            return
            
        qty_str = self.txt_qty.text().strip()
        if not qty_str:
            QMessageBox.warning(self, "Validation Error", "Quantity cannot be empty.")
            return
        if not qty_str.isdigit() or int(qty_str) <= 0:
            QMessageBox.warning(self, "Validation Error", "Quantity must be a positive integer.")
            return
        qty = int(qty_str)
        
        day = self.txt_expiry_day.text().strip()
        month = self.txt_expiry_month.text().strip()
        year = self.txt_expiry_year.text().strip()
        
        expiry = ""
        if day or month or year:
            if not (day and month and year):
                QMessageBox.warning(self, "Validation Error", "Please fill in all expiry date fields (Day, Month, Year) or leave them all empty.")
                return
            try:
                day_int = int(day)
                month_int = int(month)
                year_int = int(year)
                expiry = f"{year_int:04d}-{month_int:02d}-{day_int:02d}"
                datetime.datetime.strptime(expiry, "%Y-%m-%d")
            except ValueError:
                QMessageBox.warning(self, "Validation Error", "Expiry Date must be a valid calendar date.")
                return
                
        batch = self.txt_batch.text().strip()
        if not batch:
            import time
            batch = f"BAT-{time.strftime('%Y%m%d%H%M')}"
            
        shelf = self.txt_shelf.text().strip()
        donor = self.txt_donor.text().strip() or "General Donor"
        notes = self.txt_notes.toPlainText().strip()
        
        try:
            inv_id = pharmacy_service.add_donation(
                self.selected_med_id, qty, expiry, batch, shelf, donor, notes
            )
            QMessageBox.information(self, "Success", f"Donation recorded successfully! Inventory ID: {inv_id}")
            self.donation_saved.emit()
            self.clear_form()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to record donation: {str(e)}")

# ==========================================
# 💊 SCREEN: DISPENSE FORM
# ==========================================

class DispenseScreen(QWidget):
    patient_registered = pyqtSignal()
    dispense_confirmed = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Left Panel: Active Stock Autocomplete List
        left_panel = QFrame()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        lbl_search = QLabel("Search Active Stock (type Trade or Scientific Name):")
        lbl_search.setStyleSheet("color: #cbd5e1; font-weight: bold;")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Type name...")
        self.search_input.textChanged.connect(self.filter_stock)
        
        self.stock_list = QTableWidget()
        self.stock_list.setColumnCount(6)
        self.stock_list.setHorizontalHeaderLabels([
            "Inv ID", "Trade Name", "Batch", "Expiry", "Available Qty", "Shelf"
        ])
        self.stock_list.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.stock_list.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.stock_list.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.stock_list.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.stock_list.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.stock_list.itemSelectionChanged.connect(self.stock_selected)
        self.stock_list.itemActivated.connect(self.stock_activated)
        
        left_layout.addWidget(lbl_search)
        left_layout.addWidget(self.search_input)
        left_layout.addWidget(self.stock_list)
        
        # Alternative suggestions table under self.stock_list
        self.lbl_alt_title = QLabel("Alternative Brands In Stock (Same Active Ingredient):")
        self.lbl_alt_title.setStyleSheet("color: #cbd5e1; font-weight: bold; margin-top: 10px;")
        
        self.alt_table = QTableWidget()
        self.alt_table.setColumnCount(5)
        self.alt_table.setHorizontalHeaderLabels([
            "Alternative Brand", "Batch", "Expiry", "Available Qty", "Manufacturer"
        ])
        self.alt_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.alt_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.alt_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.alt_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.alt_table.setFixedHeight(100)
        self.alt_table.itemDoubleClicked.connect(self.alternative_double_clicked)
        
        left_layout.addWidget(self.lbl_alt_title)
        left_layout.addWidget(self.alt_table)
        
        layout.addWidget(left_panel, stretch=3)
        
        # Right Panel: Input Details Form
        right_panel = QFrame()
        right_panel.setFrameShape(QFrame.Shape.StyledPanel)
        right_panel.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(20, 20, 20, 20)
        right_layout.setSpacing(12)
        
        form_title = QLabel("Confirm Dispensing Transaction:")
        form_title.setStyleSheet("color: #ffffff; font-weight: bold; font-size: 11pt; border: none;")
        right_layout.addWidget(form_title)
        
        # Form grid
        form_grid = QGridLayout()
        form_grid.setSpacing(10)
        
        lbl_med = QLabel("Selected Stock:")
        lbl_med.setStyleSheet("color: #cbd5e1; border: none;")
        self.lbl_selected_stock = QLabel("[None Selected]")
        self.lbl_selected_stock.setStyleSheet("color: #3b82f6; font-weight: bold; border: none;")
        
        lbl_pat = QLabel("Patient Name:")
        lbl_pat.setStyleSheet("color: #cbd5e1; border: none;")
        
        pat_combo_layout = QHBoxLayout()
        self.cbo_patient = QComboBox()
        self.cbo_patient.setEditable(True)
        
        btn_new_pat = QPushButton("+ Register")
        btn_new_pat.setObjectName("SecondaryButton")
        btn_new_pat.setMaximumHeight(26)
        btn_new_pat.clicked.connect(self.open_patient_reg_dialog)
        
        pat_combo_layout.addWidget(self.cbo_patient, stretch=3)
        pat_combo_layout.addWidget(btn_new_pat, stretch=1)
        
        # Patients Requiring this Monthly
        lbl_drug_pats = QLabel("Patients requiring this monthly:")
        lbl_drug_pats.setStyleSheet("color: #cbd5e1; border: none; font-size: 8.5pt;")
        self.lbl_monthly_pats = QLabel("Select a medicine to view patients list.")
        self.lbl_monthly_pats.setStyleSheet("color: #9b59b6; font-style: italic; border: none; font-size: 8.5pt;")
        self.lbl_monthly_pats.setWordWrap(True)
        
        # Patient Info (diseases and monthly matching)
        self.lbl_pat_info = QLabel("")
        self.lbl_pat_info.setStyleSheet("color: #cbd5e1; font-style: italic; border: none; font-size: 9pt;")
        self.lbl_pat_info.setWordWrap(True)
        
        self.cbo_patient.currentTextChanged.connect(self.update_patient_info_labels)
        
        lbl_qty = QLabel("Qty Dispensed:")
        lbl_qty.setStyleSheet("color: #cbd5e1; border: none;")
        self.txt_qty = QLineEdit()
        
        lbl_by = QLabel("Dispensed By:")
        lbl_by.setStyleSheet("color: #cbd5e1; border: none;")
        self.txt_by = QLineEdit()
        self.txt_by.setText("Volunteer Staff")
        
        lbl_notes = QLabel("Notes:")
        lbl_notes.setStyleSheet("color: #cbd5e1; border: none;")
        self.txt_notes = QTextEdit()
        self.txt_notes.setMaximumHeight(50)
        
        form_grid.addWidget(lbl_med, 0, 0)
        form_grid.addWidget(self.lbl_selected_stock, 0, 1)
        
        form_grid.addWidget(lbl_pat, 1, 0)
        form_grid.addLayout(pat_combo_layout, 1, 1)
        
        form_grid.addWidget(lbl_drug_pats, 2, 0)
        form_grid.addWidget(self.lbl_monthly_pats, 2, 1)
        
        form_grid.addWidget(QLabel(""), 3, 0)
        form_grid.addWidget(self.lbl_pat_info, 3, 1)
        
        form_grid.addWidget(lbl_qty, 4, 0)
        form_grid.addWidget(self.txt_qty, 4, 1)
        form_grid.addWidget(lbl_by, 5, 0)
        form_grid.addWidget(self.txt_by, 5, 1)
        form_grid.addWidget(lbl_notes, 6, 0)
        form_grid.addWidget(self.txt_notes, 6, 1)
        
        right_layout.addLayout(form_grid)
        
        # Save Buttons
        btns_layout = QHBoxLayout()
        btn_confirm = QPushButton("Confirm Dispense")
        btn_confirm.setObjectName("ActionButton")
        btn_confirm.clicked.connect(self.confirm_dispense)
        
        btn_clear = QPushButton("Clear")
        btn_clear.setObjectName("SecondaryButton")
        btn_clear.clicked.connect(self.clear_form)
        
        btns_layout.addWidget(btn_confirm)
        btns_layout.addWidget(btn_clear)
        right_layout.addLayout(btns_layout)
        
        layout.addWidget(right_panel, stretch=2)
        
        self.selected_inv_id = None
        self.selected_trade_name = None
        self.selected_scientific = None
        self.selected_batch = None
        self.selected_max_qty = 0
        
        # Setup event filters and keyboard focus routing
        self.search_input.installEventFilter(self)
        self.txt_notes.installEventFilter(self)
        self.txt_qty.returnPressed.connect(self.txt_notes.setFocus)
        
        self.refresh_patients_combo()
        self.refresh_stock_data()

    def refresh_patients_combo(self):
        self.cbo_patient.blockSignals(True)
        self.cbo_patient.clear()
        self.cbo_patient.addItem("")
        patients = pharmacy_service.get_all_patients()
        for p in patients:
            self.cbo_patient.addItem(p.name)
        self.cbo_patient.blockSignals(False)

    def refresh_stock_data(self):
        self.filter_stock(self.search_input.text())

    def filter_stock(self, text):
        self.stock_list.setRowCount(0)
        items = pharmacy_service.get_active_stock(text)
        for b in items:
            row = self.stock_list.rowCount()
            self.stock_list.insertRow(row)
            
            self.stock_list.setItem(row, 0, QTableWidgetItem(b.inv_id))
            self.stock_list.setItem(row, 1, QTableWidgetItem(b.trade_name))
            self.stock_list.setItem(row, 2, QTableWidgetItem(b.batch))
            self.stock_list.setItem(row, 3, QTableWidgetItem(b.expiry))
            self.stock_list.setItem(row, 4, QTableWidgetItem(str(b.qty_avail)))
            self.stock_list.setItem(row, 5, QTableWidgetItem(b.shelf))

        # Check if empty results but text is not empty (Unavailable Medicine search flow)
        self.alt_table.setRowCount(0)
        self.lbl_alt_title.setText("Alternative Brands In Stock (Same Active Ingredient):")
        
        term = text.strip()
        if not items and term:
            master_meds = pharmacy_service.search_medicines(term)
            if master_meds:
                scientific = master_meds[0].scientific
                if scientific:
                    active_stock = pharmacy_service.get_active_stock()
                    alts = [item for item in active_stock if item.scientific.lower() == scientific.lower()]
                    if alts:
                        self.lbl_alt_title.setText(f"Alternatives for '{master_meds[0].name_en}' (Same Active Ingredient):")
                        for item in alts:
                            r = self.alt_table.rowCount()
                            self.alt_table.insertRow(r)
                            self.alt_table.setItem(r, 0, QTableWidgetItem(item.trade_name))
                            self.alt_table.setItem(r, 1, QTableWidgetItem(item.batch))
                            self.alt_table.setItem(r, 2, QTableWidgetItem(item.expiry))
                            self.alt_table.setItem(r, 3, QTableWidgetItem(str(item.qty_avail)))
                            self.alt_table.setItem(r, 4, QTableWidgetItem(item.manufacturer))

    def stock_selected(self):
        selected_ranges = self.stock_list.selectedRanges()
        if not selected_ranges:
            self.lbl_selected_stock.setText("[None Selected]")
            self.selected_inv_id = None
            self.lbl_monthly_pats.setText("Select a medicine to view patients list.")
            self.alt_table.setRowCount(0)
            self.lbl_alt_title.setText("Alternative Brands In Stock (Same Active Ingredient):")
            return
            
        row = selected_ranges[0].topRow()
        self.selected_inv_id = self.stock_list.item(row, 0).text()
        self.selected_trade_name = self.stock_list.item(row, 1).text()
        self.selected_batch = self.stock_list.item(row, 2).text()
        self.selected_max_qty = int(self.stock_list.item(row, 4).text())
        
        # Retrieve scientific name from database
        self.selected_scientific = ""
        items = pharmacy_service.get_inventory()
        for b in items:
            if b.inv_id == self.selected_inv_id:
                self.selected_scientific = b.scientific
                break
                
        self.lbl_selected_stock.setText(f"{self.selected_trade_name} (Avail: {self.selected_max_qty})")
        
        # Populate alternatives table if selected stock is low stock (<= 10)
        self.alt_table.setRowCount(0)
        if self.selected_max_qty <= 10 and self.selected_scientific:
            active_stock = pharmacy_service.get_active_stock()
            alts = [
                item for item in active_stock 
                if item.scientific.lower() == self.selected_scientific.lower() and item.inv_id != self.selected_inv_id
            ]
            if alts:
                self.lbl_alt_title.setText(f"Low Stock Alternatives for '{self.selected_trade_name}' (Same Active Ingredient):")
                for item in alts:
                    r = self.alt_table.rowCount()
                    self.alt_table.insertRow(r)
                    self.alt_table.setItem(r, 0, QTableWidgetItem(item.trade_name))
                    self.alt_table.setItem(r, 1, QTableWidgetItem(item.batch))
                    self.alt_table.setItem(r, 2, QTableWidgetItem(item.expiry))
                    self.alt_table.setItem(r, 3, QTableWidgetItem(str(item.qty_avail)))
                    self.alt_table.setItem(r, 4, QTableWidgetItem(item.manufacturer))
            else:
                self.lbl_alt_title.setText("No alternative brands currently in stock.")
        else:
            self.lbl_alt_title.setText("Alternative Brands In Stock (Same Active Ingredient):")
        
        # Display patients requiring this drug monthly
        req_pats = []
        patients = pharmacy_service.get_all_patients()
        for p in patients:
            meds_req = p.meds.lower()
            if meds_req != "none" and (self.selected_trade_name.lower() in meds_req or (self.selected_scientific and self.selected_scientific.lower() in meds_req)):
                req_pats.append(f"{p.name} ({p.phone})")
                
        if req_pats:
            self.lbl_monthly_pats.setText(", ".join(req_pats))
        else:
            self.lbl_monthly_pats.setText("No registered patients require this monthly.")
            
        self.update_patient_info_labels()

    def alternative_double_clicked(self, item):
        row = item.row()
        trade_name = self.alt_table.item(row, 0).text()
        batch = self.alt_table.item(row, 1).text()
        
        # Find and select in self.stock_list
        for r in range(self.stock_list.rowCount()):
            if self.stock_list.item(r, 1).text() == trade_name and self.stock_list.item(r, 2).text() == batch:
                self.stock_list.setCurrentCell(r, 0)
                break

    def update_patient_info_labels(self):
        pat_name = self.cbo_patient.currentText().strip()
        if not pat_name:
            self.lbl_pat_info.setText("")
            return
            
        # Find patient details
        patient = None
        patients = pharmacy_service.get_all_patients()
        for p in patients:
            if p.name.lower() == pat_name.lower():
                patient = p
                break
                
        if patient:
            diseases = patient.diseases if patient.diseases else "None"
            meds = patient.meds if patient.meds else "None"
            
            # Check for monthly medicine match
            drug_match = False
            if self.selected_inv_id and meds != "None":
                meds_lower = meds.lower()
                if self.selected_trade_name.lower() in meds_lower or (self.selected_scientific and self.selected_scientific.lower() in meds_lower):
                    drug_match = True
                    
            info_text = f"Chronic Diseases: {diseases}\nMonthly Medicines: {meds}"
            if drug_match:
                info_text += "\n(MATCH: Required Monthly!)"
                self.lbl_pat_info.setStyleSheet("color: #2ecc71; font-weight: bold; border: none; font-size: 9pt;")
            else:
                if meds != "None" and self.selected_inv_id:
                    info_text += "\n(Note: Selected drug not on monthly list)"
                    self.lbl_pat_info.setStyleSheet("color: #94a3b8; font-style: italic; border: none; font-size: 9pt;")
                else:
                    self.lbl_pat_info.setStyleSheet("color: #3498db; font-style: italic; border: none; font-size: 9pt;")
            self.lbl_pat_info.setText(info_text)
        else:
            self.lbl_pat_info.setText("New patient. Will prompt for registration on save.")
            self.lbl_pat_info.setStyleSheet("color: #e74c3c; font-style: italic; border: none; font-size: 9pt;")

    def open_patient_reg_dialog(self):
        dialog = RegisterPatientDialog(self)
        dialog.txt_name.setText(self.cbo_patient.currentText())
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # Refresh combo box and select
            self.refresh_patients_combo()
            self.cbo_patient.setCurrentText(dialog.new_patient_name)
            self.patient_registered.emit()

    def clear_form(self):
        self.lbl_selected_stock.setText("[None Selected]")
        self.selected_inv_id = None
        self.lbl_monthly_pats.setText("Select a medicine to view patients list.")
        self.lbl_pat_info.setText("")
        self.cbo_patient.setCurrentIndex(0)
        self.txt_qty.clear()
        self.txt_by.setText("Volunteer Staff")
        self.txt_notes.clear()
        self.stock_list.clearSelection()

    def confirm_dispense(self):
        if not self.selected_inv_id:
            QMessageBox.warning(self, "Validation Error", "Please select a stock item from the left list.")
            return
            
        patient_name = self.cbo_patient.currentText().strip()
        if not patient_name:
            QMessageBox.warning(self, "Validation Error", "Please select or type a Patient Name.")
            return
            
        qty_str = self.txt_qty.text().strip()
        if not qty_str:
            QMessageBox.warning(self, "Validation Error", "Quantity cannot be empty.")
            return
        if not qty_str.isdigit() or int(qty_str) <= 0:
            QMessageBox.warning(self, "Validation Error", "Quantity must be a positive integer.")
            return
        qty = int(qty_str)
        
        if qty > self.selected_max_qty:
            QMessageBox.warning(self, "Validation Error", f"Insufficient stock! Only {self.selected_max_qty} units are available.")
            return
            
        # Verify if patient registered
        pat_exists = False
        patients = pharmacy_service.get_all_patients()
        for p in patients:
            if p.name.lower() == patient_name.lower():
                pat_exists = True
                patient_name = p.name # Normalize case to registered name
                break
                
        if not pat_exists:
            resp = QMessageBox.question(
                self, "New Patient",
                f"Patient '{patient_name}' is not registered. Would you like to register them now?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if resp == QMessageBox.StandardButton.Yes:
                self.open_patient_reg_dialog()
                return
            else:
                return
                
        disp_by = self.txt_by.text().strip() or "Volunteer Staff"
        notes = self.txt_notes.toPlainText().strip()
        
        try:
            disp_id = pharmacy_service.dispense_medicine(
                patient_name, self.selected_inv_id, qty, disp_by, notes
            )
            QMessageBox.information(self, "Success", f"Dispensing transaction confirmed! ID: {disp_id}")
            self.dispense_confirmed.emit()
            self.clear_form()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to record dispensing: {str(e)}")

    def stock_activated(self, item):
        self.txt_qty.setFocus()
        self.txt_qty.selectAll()

    def eventFilter(self, obj, event):
        if hasattr(self, 'search_input') and obj == self.search_input and event.type() == event.Type.KeyPress:
            if event.key() == Qt.Key.Key_Down:
                if self.stock_list.rowCount() > 0:
                    self.stock_list.setFocus()
                    self.stock_list.setCurrentCell(0, 0)
                    return True
        elif hasattr(self, 'txt_notes') and obj == self.txt_notes and event.type() == event.Type.KeyPress:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self.confirm_dispense()
                return True
        return super().eventFilter(obj, event)

    def refresh_data(self):
        self.refresh_patients_combo()
        self.refresh_stock_data()
        self.clear_form()
        self.search_input.setFocus()

# ==========================================
# 🆕 DIALOG: REGISTER NEW PATIENT
# ==========================================

class RegisterPatientDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Register New Patient")
        self.setFixedSize(360, 300)
        self.setStyleSheet(parent.parent().styleSheet())
        
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Grid
        grid = QGridLayout()
        grid.setSpacing(8)
        
        lbl_name = QLabel("Patient Name:")
        self.txt_name = QLineEdit()
        
        lbl_phone = QLabel("Phone Number:")
        self.txt_phone = QLineEdit()
        
        lbl_age = QLabel("Age:")
        self.txt_age = QLineEdit()
        
        self.chk_chronic = QCheckBox("Patient has Chronic Diseases?")
        self.chk_chronic.stateChanged.connect(self.toggle_chronic_inputs)
        
        self.lbl_diseases = QLabel("Chronic Diseases:")
        self.lbl_diseases.setEnabled(False)
        self.txt_diseases = QLineEdit()
        self.txt_diseases.setEnabled(False)
        self.txt_diseases.setStyleSheet("background-color: #334155; color: #94a3b8;")
        
        self.lbl_meds = QLabel("Monthly Medicines:")
        self.lbl_meds.setEnabled(False)
        self.txt_meds = QLineEdit()
        self.txt_meds.setEnabled(False)
        self.txt_meds.setStyleSheet("background-color: #334155; color: #94a3b8;")
        
        grid.addWidget(lbl_name, 0, 0)
        grid.addWidget(self.txt_name, 0, 1)
        grid.addWidget(lbl_phone, 1, 0)
        grid.addWidget(self.txt_phone, 1, 1)
        grid.addWidget(lbl_age, 2, 0)
        grid.addWidget(self.txt_age, 2, 1)
        grid.addWidget(self.chk_chronic, 3, 0, 1, 2)
        grid.addWidget(self.lbl_diseases, 4, 0)
        grid.addWidget(self.txt_diseases, 4, 1)
        grid.addWidget(self.lbl_meds, 5, 0)
        grid.addWidget(self.txt_meds, 5, 1)
        
        layout.addLayout(grid)
        
        # Buttons
        btns = QHBoxLayout()
        btn_save = QPushButton("Save Patient")
        btn_save.setObjectName("ActionButton")
        btn_save.clicked.connect(self.save_patient)
        
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryButton")
        btn_cancel.clicked.connect(self.reject)
        
        btns.addWidget(btn_save)
        btns.addWidget(btn_cancel)
        layout.addLayout(btns)
        
        self.new_patient_name = ""

    def toggle_chronic_inputs(self, state):
        is_checked = (state == 2)
        self.lbl_diseases.setEnabled(is_checked)
        self.txt_diseases.setEnabled(is_checked)
        self.lbl_meds.setEnabled(is_checked)
        self.txt_meds.setEnabled(is_checked)
        
        if is_checked:
            self.txt_diseases.setStyleSheet("background-color: #1e293b; color: #f8fafc;")
            self.txt_meds.setStyleSheet("background-color: #1e293b; color: #f8fafc;")
        else:
            self.txt_diseases.setStyleSheet("background-color: #334155; color: #94a3b8;")
            self.txt_diseases.clear()
            self.txt_meds.setStyleSheet("background-color: #334155; color: #94a3b8;")
            self.txt_meds.clear()

    def save_patient(self):
        name = self.txt_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation Error", "Please enter patient name.")
            return
            
        # Check duplicate
        patients = pharmacy_service.get_all_patients()
        for p in patients:
            if p.name.lower() == name.lower():
                QMessageBox.warning(self, "Validation Error", "A patient with this name is already registered.")
                return
                
        phone = self.txt_phone.text().strip()
        age_str = self.txt_age.text().strip()
        age = None
        if age_str:
            if not age_str.isdigit():
                QMessageBox.warning(self, "Validation Error", "Age must be a number.")
                return
            age = int(age_str)
            
        diseases = "None"
        meds = "None"
        if self.chk_chronic.isChecked():
            diseases = self.txt_diseases.text().strip() or "Chronic Disease"
            meds = self.txt_meds.text().strip() or "None"
            
        try:
            pat = pharmacy_service.register_patient(name, phone, age, diseases, meds)
            self.new_patient_name = pat.name
            QMessageBox.information(
                self, "Success",
                f"Patient registered successfully! ID: {pat.pat_id}"
            )
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to register patient: {str(e)}")

# ==========================================
# ⚠️ SCREEN: SHORTAGE REPORT
# ==========================================

class ShortageScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        header_layout = QHBoxLayout()
        info_lbl = QLabel("Low Stock or Out of Stock Inventory Batches (Quantity <= 10):")
        info_lbl.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 11pt;")
        
        self.btn_export = QPushButton("📊 Export to Excel")
        self.btn_export.setObjectName("SecondaryButton")
        self.btn_export.clicked.connect(self.export_to_excel)
        
        header_layout.addWidget(info_lbl)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_export)
        layout.addLayout(header_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Inventory ID", "Trade Name", "Scientific Name", "Batch Number", 
            "Expiry Date", "Qty Available", "Shelf Location", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

    def export_to_excel(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Shortage Report", "shortage_report.xlsx", "Excel Files (*.xlsx)"
        )
        if file_path:
            try:
                from excel_exporter import export_to_xlsx
                items = pharmacy_service.get_shortage_items()
                headers = [
                    "Inventory ID", "Trade Name", "Scientific Name", "Batch Number", 
                    "Expiry Date", "Qty Available", "Shelf Location", "Status"
                ]
                rows = [
                    [
                        b.inv_id, b.trade_name, b.scientific, b.batch, b.expiry,
                        b.qty_avail, b.shelf, pharmacy_service.get_inventory_status(b.qty_avail, b.expiry)
                    ]
                    for b in items
                ]
                export_to_xlsx(file_path, "Shortage Report", headers, rows)
                QMessageBox.information(self, "Success", f"Data exported successfully to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export data: {str(e)}")
        
        self.refresh_data()

    def refresh_data(self):
        self.table.setRowCount(0)
        items = pharmacy_service.get_shortage_items()
        for b in items:
            b.status = get_inventory_status(b.qty_avail, b.expiry)
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            self.table.setItem(row, 0, QTableWidgetItem(b.inv_id))
            self.table.setItem(row, 1, QTableWidgetItem(b.trade_name))
            self.table.setItem(row, 2, QTableWidgetItem(b.scientific))
            self.table.setItem(row, 3, QTableWidgetItem(b.batch))
            self.table.setItem(row, 4, QTableWidgetItem(b.expiry))
            self.table.setItem(row, 5, QTableWidgetItem(str(b.qty_avail)))
            self.table.setItem(row, 6, QTableWidgetItem(b.shelf))
            
            status_item = QTableWidgetItem(b.status)
            if b.status == "Expired" or b.status == "Out of Stock":
                status_item.setForeground(QColor("#ef4444"))
            else:
                status_item.setForeground(QColor("#f59e0b"))
            self.table.setItem(row, 7, status_item)

# ==========================================
# ⚙️ SCREEN: DATABASE ADMIN (BACKUP & RESTORE)
# ==========================================

class DatabaseAdminScreen(QWidget):
    database_restored = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title_lbl = QLabel("System Database Administration Tools")
        title_lbl.setStyleSheet("color: #ffffff; font-weight: bold; font-size: 14pt;")
        layout.addWidget(title_lbl)
        
        # Main Layout split horizontally
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        # 1. Backup Card
        backup_card = QFrame()
        backup_card.setFrameShape(QFrame.Shape.StyledPanel)
        backup_card.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        backup_layout = QVBoxLayout(backup_card)
        backup_layout.setContentsMargins(20, 20, 20, 20)
        backup_layout.setSpacing(15)
        
        lbl_backup_title = QLabel("📦 Database Backup")
        lbl_backup_title.setStyleSheet("color: #3b82f6; font-weight: bold; font-size: 12pt; border: none;")
        lbl_backup_desc = QLabel(
            "Create a manual backup copy of the pharmacy database file.\n\n"
            "This will copy all current medicines, inventory levels, patient details, and "
            "dispensing ledgers into a separate SQLite database file. You can save it to an "
            "external flash drive or a cloud sync folder for safety."
        )
        lbl_backup_desc.setStyleSheet("color: #cbd5e1; border: none; font-size: 9.5pt;")
        lbl_backup_desc.setWordWrap(True)
        
        btn_backup = QPushButton("Create Manual Backup")
        btn_backup.setObjectName("ActionButton")
        btn_backup.clicked.connect(self.create_backup)
        
        backup_layout.addWidget(lbl_backup_title)
        backup_layout.addWidget(lbl_backup_desc)
        backup_layout.addStretch()
        backup_layout.addWidget(btn_backup)
        
        # 2. Restore Card
        restore_card = QFrame()
        restore_card.setFrameShape(QFrame.Shape.StyledPanel)
        restore_card.setStyleSheet("background-color: #1e293b; border: 1px solid #334155; border-radius: 6px;")
        restore_layout = QVBoxLayout(restore_card)
        restore_layout.setContentsMargins(20, 20, 20, 20)
        restore_layout.setSpacing(15)
        
        lbl_restore_title = QLabel("⚠️ Database Restore")
        lbl_restore_title.setStyleSheet("color: #ef4444; font-weight: bold; font-size: 12pt; border: none;")
        lbl_restore_desc = QLabel(
            "Restore the application data from a previous database backup.\n\n"
            "Warning: Restoring will overwrite all current system data. The system will "
            "validate the database schema of the selected file before performing the restore "
            "to prevent corruption. Ensure you confirm the source file before proceeding."
        )
        lbl_restore_desc.setStyleSheet("color: #cbd5e1; border: none; font-size: 9.5pt;")
        lbl_restore_desc.setWordWrap(True)
        
        btn_restore = QPushButton("Restore from Backup")
        btn_restore.setObjectName("SecondaryButton")
        btn_restore.setStyleSheet("background-color: #c0392b; color: white;")
        btn_restore.clicked.connect(self.restore_backup)
        
        restore_layout.addWidget(lbl_restore_title)
        restore_layout.addWidget(lbl_restore_desc)
        restore_layout.addStretch()
        restore_layout.addWidget(btn_restore)
        
        content_layout.addWidget(backup_card)
        content_layout.addWidget(restore_card)
        
        layout.addLayout(content_layout)
        layout.addStretch()
        
    def create_backup(self):
        import time
        default_name = f"pharmacy_backup_{time.strftime('%Y%m%d_%H%M%S')}.db"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Database Backup", default_name, "SQLite Database Files (*.db)"
        )
        if file_path:
            try:
                pharmacy_service.backup_database(file_path)
                QMessageBox.information(
                    self, "Success", 
                    f"Database backup created successfully!\nSaved to:\n{file_path}"
                )
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to create database backup: {str(e)}")
                
    def restore_backup(self):
        resp = QMessageBox.question(
            self, "Confirm Database Restore",
            "Are you sure you want to restore the database?\n\n"
            "This will overwrite all current pharmacy data and cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if resp != QMessageBox.StandardButton.Yes:
            return
            
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Database Backup to Restore", "", "SQLite Database Files (*.db)"
        )
        if file_path:
            try:
                pharmacy_service.restore_database(file_path)
                QMessageBox.information(
                    self, "Success", 
                    "Database restored successfully!\nAll pharmacy records have been updated."
                )
                self.database_restored.emit()
            except Exception as e:
                QMessageBox.critical(self, "Restore Failed", f"Failed to restore database: {str(e)}")

# ==========================================
# ℹ️ DIALOG: ABOUT SYSTEM
# ==========================================

class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("About System")
        self.setFixedSize(420, 320)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)
        
        # App Title
        app_title = QLabel("Charity Pharmacy Management System")
        app_title.setStyleSheet("color: #3b82f6; font-weight: bold; font-size: 13pt; border: none;")
        app_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Version
        version_lbl = QLabel("Version: 1.0")
        version_lbl.setStyleSheet("color: #64748b; font-size: 9.5pt; font-weight: bold; border: none;")
        version_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet("color: #334155; border: none; background-color: #334155; max-height: 1px;")
        
        # Details
        details_layout = QVBoxLayout()
        details_layout.setSpacing(8)
        
        lbl_dev_title = QLabel("Developed by:")
        lbl_dev_title.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 9.5pt; border: none;")
        
        lbl_dev_name = QLabel("Dr. Mohamed Zaghloul")
        lbl_dev_name.setStyleSheet("color: #ffffff; font-size: 11pt; font-weight: bold; padding-left: 10px; border: none;")
        
        lbl_purpose_title = QLabel("Purpose:")
        lbl_purpose_title.setStyleSheet("color: #cbd5e1; font-weight: bold; font-size: 9.5pt; border: none;")
        
        lbl_purpose_desc = QLabel(
            "A desktop system designed to help charity pharmacies manage:\n"
            "• Medicine donations tracking\n"
            "• Real-time inventory status\n"
            "• Patient dispensing history logs\n"
            "• Drug shortage and expiry monitoring"
        )
        lbl_purpose_desc.setStyleSheet("color: #94a3b8; font-size: 9.5pt; line-height: 1.3; padding-left: 10px; border: none;")
        lbl_purpose_desc.setWordWrap(True)
        
        details_layout.addWidget(lbl_dev_title)
        details_layout.addWidget(lbl_dev_name)
        details_layout.addWidget(lbl_purpose_title)
        details_layout.addWidget(lbl_purpose_desc)
        
        # Close Button
        btn_close = QPushButton("Close")
        btn_close.setObjectName("ActionButton")
        btn_close.clicked.connect(self.accept)
        
        layout.addWidget(app_title)
        layout.addWidget(version_lbl)
        layout.addWidget(divider)
        layout.addLayout(details_layout)
        layout.addStretch()
        layout.addWidget(btn_close)
