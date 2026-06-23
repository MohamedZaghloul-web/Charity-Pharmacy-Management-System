import sys
import logger
logger.setup_logging()

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QPushButton, QLabel, QFrame
)
from PyQt6.QtCore import Qt, QSize, QRectF
from PyQt6.QtGui import QFont, QIcon

# Import screens
from screens import (
    DashboardScreen, MedicinesSearchScreen, InventoryScreen,
    PatientsScreen, DispensingScreen, AddDonationScreen,
    DispenseScreen, ShortageScreen, DatabaseAdminScreen, AboutDialog
)
from services import pharmacy_service

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Charity Pharmacy Management System")
        self.setMinimumSize(1100, 700)
        self.init_ui()

    def init_ui(self):
        # Main central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main horizontal layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 1. SIDEBAR PANEL
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(5)
        
        # Sidebar Logo / Header
        logo_label = QLabel("CHARITY\nPHARMACY")
        logo_label.setObjectName("LogoLabel")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        sidebar_layout.addWidget(logo_label)
        
        nav_label = QLabel("SYSTEM NAV")
        nav_label.setObjectName("NavLabel")
        nav_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        nav_label.setContentsMargins(15, 10, 15, 5)
        sidebar_layout.addWidget(nav_label)
        
        # Navigation Buttons (Title, Screen Class)
        self.nav_items = [
            ("🏠 Dashboard", DashboardScreen),
            ("🔍 Medicines Search", MedicinesSearchScreen),
            ("📦 Inventory Stock", InventoryScreen),
            ("👥 Patients Registry", PatientsScreen),
            ("📋 Dispensing Log", DispensingScreen),
            ("➕ Add Donation Form", AddDonationScreen),
            ("💊 Dispense Form", DispenseScreen),
            ("⚠️ Shortage Report", ShortageScreen),
            ("⚙️ Database Admin", DatabaseAdminScreen)
        ]
        
        self.nav_buttons = []
        for i, (title, screen_cls) in enumerate(self.nav_items):
            btn = QPushButton(title)
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=i: self.switch_screen(idx))
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)
            
        sidebar_layout.addStretch()
        
        # Add About button at the bottom of the sidebar
        btn_about = QPushButton("ℹ️ About System")
        btn_about.setObjectName("NavButton")
        btn_about.setStyleSheet("color: #94a3b8; font-weight: bold; border-top: 1px solid #334155; padding-top: 15px; padding-bottom: 15px; border-radius: 0px;")
        btn_about.clicked.connect(self.show_about_dialog)
        sidebar_layout.addWidget(btn_about)
        
        main_layout.addWidget(sidebar, stretch=1)
        
        # 2. MAIN CONTENT AREA (Header + Stacked Screens)
        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Header Banner
        self.header_bar = QFrame()
        self.header_bar.setObjectName("HeaderBar")
        header_layout = QHBoxLayout(self.header_bar)
        header_layout.setContentsMargins(20, 0, 20, 0)
        
        self.header_title = QLabel("CHARITY PHARMACY INVENTORY DASHBOARD")
        self.header_title.setObjectName("HeaderTitle")
        self.header_title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        header_layout.addWidget(self.header_title)
        
        content_layout.addWidget(self.header_bar)
        
        # Stacked Widget for Screens
        self.screen_stack = QStackedWidget()
        
        # Initialize and add all screens
        self.screens = []
        for title, screen_cls in self.nav_items:
            screen = screen_cls()
            self.screen_stack.addWidget(screen)
            self.screens.append(screen)
            
        # Connect cross-screen navigation signals
        self.screens[6].patient_registered.connect(self.refresh_patient_registry_everywhere) # DispenseForm -> refresh patients
        self.screens[5].donation_saved.connect(self.refresh_stock_everywhere) # AddDonation -> refresh stock
        self.screens[6].dispense_confirmed.connect(self.refresh_all_ledgers) # DispenseForm -> refresh stock & dispensing log
        self.screens[3].register_patient_clicked.connect(self.go_to_patient_form) # Patients -> AddPatient (or display dialog)
        self.screens[8].database_restored.connect(self.refresh_everything) # DatabaseAdmin -> refresh all screens
        
        content_layout.addWidget(self.screen_stack)
        
        # Footer Bar
        footer_bar = QFrame()
        footer_bar.setStyleSheet("background-color: #0f172a; border-top: 1px solid #334155;")
        footer_layout = QHBoxLayout(footer_bar)
        footer_layout.setContentsMargins(20, 5, 20, 5)
        
        lbl_footer = QLabel("Version 1.0 | Developed by Dr. Mohamed Zaghloul")
        lbl_footer.setStyleSheet("color: #64748b; font-size: 8.5pt;")
        lbl_footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer_layout.addWidget(lbl_footer)
        
        content_layout.addWidget(footer_bar)
        
        main_layout.addWidget(content_container, stretch=4)
        
        # Select first screen by default
        self.switch_screen(0)

    def switch_screen(self, index):
        self.screen_stack.setCurrentIndex(index)
        self.header_title.setText(self.nav_items[index][0].split(" ", 1)[1].upper())
        
        # Update checked button status
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
            
        # Force refresh data on screen focus
        if hasattr(self.screens[index], "refresh_data"):
            self.screens[index].refresh_data()

    def go_to_patient_form(self):
        # We can trigger patient registration from the Patients Registry screen by opening a dialog
        pass

    def refresh_patient_registry_everywhere(self):
        # Reload patient lists in DispenseForm combobox
        self.screens[6].refresh_patients_combo()
        # Reload Patient screen table
        self.screens[3].refresh_data()

    def refresh_stock_everywhere(self):
        # Reload inventory list inside DispenseForm
        self.screens[6].refresh_stock_data()
        # Reload Inventory screen table
        self.screens[2].refresh_data()
        # Reload Shortage screen table
        self.screens[7].refresh_data()
        # Reload Dashboard
        self.screens[0].refresh_data()

    def refresh_all_ledgers(self):
        self.refresh_stock_everywhere()
        self.screens[4].refresh_data() # Dispensing screen log

    def refresh_everything(self):
        self.refresh_patient_registry_everywhere()
        self.refresh_all_ledgers()

    def closeEvent(self, event):
        try:
            pharmacy_service.run_auto_backup()
        except Exception as e:
            print(f"Failed to execute auto backup on close: {e}", file=sys.stderr)
        event.accept()

    def show_about_dialog(self):
        dialog = AboutDialog(self)
        dialog.exec()

def get_qss():
    return """
    QMainWindow {
        background-color: #0f172a;
    }
    
    #Sidebar {
        background-color: #1e293b;
        border-right: 1px solid #334155;
        min-width: 200px;
        max-width: 250px;
    }
    
    #LogoLabel {
        color: #f8fafc;
        padding-top: 25px;
        padding-bottom: 25px;
        border-bottom: 1px solid #334155;
    }
    
    #NavLabel {
        color: #64748b;
        font-weight: bold;
    }
    
    #NavButton {
        color: #cbd5e1;
        background-color: transparent;
        border: none;
        text-align: left;
        padding: 10px 15px;
        font-family: "Segoe UI";
        font-size: 10pt;
    }
    
    #NavButton:hover {
        background-color: #334155;
        color: #f8fafc;
    }
    
    #NavButton:checked {
        background-color: #3b82f6;
        color: #ffffff;
        font-weight: bold;
    }
    
    #HeaderBar {
        background-color: #22313f;
        min-height: 50px;
        max-height: 50px;
        border-bottom: 1px solid #334155;
    }
    
    #HeaderTitle {
        color: #ffffff;
        font-family: "Segoe UI";
    }
    
    QTableWidget {
        background-color: #1e293b;
        color: #cbd5e1;
        gridline-color: #334155;
        border: 1px solid #334155;
        font-family: "Segoe UI";
        font-size: 9.5pt;
    }
    
    QHeaderView::section {
        background-color: #0f172a;
        color: #f8fafc;
        padding: 6px;
        font-weight: bold;
        border: 1px solid #334155;
    }
    
    QTableWidget::item:selected {
        background-color: #3b82f6;
        color: #ffffff;
    }
    
    QLabel {
        font-family: "Segoe UI";
    }
    
    /* Input Form Styles */
    QLineEdit, QComboBox, QTextEdit {
        background-color: #1e293b;
        color: #f8fafc;
        border: 1px solid #475569;
        border-radius: 4px;
        padding: 5px;
        font-family: "Segoe UI";
        font-size: 10pt;
    }
    
    QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
        border: 1px solid #3b82f6;
    }
    
    QPushButton#ActionButton {
        background-color: #3b82f6;
        color: #ffffff;
        border: none;
        border-radius: 4px;
        padding: 8px 15px;
        font-family: "Segoe UI";
        font-size: 10pt;
        font-weight: bold;
    }
    
    QPushButton#ActionButton:hover {
        background-color: #2563eb;
    }
    
    QPushButton#ActionButton:pressed {
        background-color: #1d4ed8;
    }
    
    QPushButton#SecondaryButton {
        background-color: #475569;
        color: #ffffff;
        border: none;
        border-radius: 4px;
        padding: 8px 15px;
        font-family: "Segoe UI";
        font-size: 10pt;
        font-weight: bold;
    }
    
    QPushButton#SecondaryButton:hover {
        background-color: #334155;
    }
    
    /* Scrollbars */
    QScrollBar:vertical {
        border: none;
        background: #1e293b;
        width: 10px;
        margin: 0px;
    }
    
    QScrollBar::handle:vertical {
        background: #475569;
        min-height: 20px;
        border-radius: 5px;
    }
    
    QScrollBar::handle:vertical:hover {
        background: #64748b;
    }
    
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }
    """

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(get_qss())
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
