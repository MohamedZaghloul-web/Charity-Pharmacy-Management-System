import sys
import os
import traceback
from datetime import datetime

if getattr(sys, 'frozen', False):
    exe_dir = os.path.dirname(sys.executable)
    LOGS_DIR = os.path.join(exe_dir, "logs")
else:
    LOGS_DIR = r"e:\الصيدليه\logs"

def setup_logging():
    os.makedirs(LOGS_DIR, exist_ok=True)
    sys.excepthook = handle_exception

def handle_exception(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
        
    log_file = os.path.join(LOGS_DIR, "error.log")
    try:
        os.makedirs(LOGS_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(f"\n=================== {timestamp} ===================\n")
            traceback.print_exception(exc_type, exc_value, exc_traceback, file=f)
    except Exception as e:
        print(f"Failed to write to log file: {e}", file=sys.stderr)
        
    try:
        from PyQt6.QtWidgets import QMessageBox, QApplication
        app = QApplication.instance()
        if app:
            QMessageBox.critical(
                None,
                "Unexpected Error",
                f"An unexpected error occurred.\nDetails have been logged to:\n{os.path.abspath(log_file)}\n\nError: {exc_value}"
            )
    except Exception as popup_err:
        print(f"Failed to show critical message box: {popup_err}", file=sys.stderr)
        
    sys.__excepthook__(exc_type, exc_value, exc_traceback)
