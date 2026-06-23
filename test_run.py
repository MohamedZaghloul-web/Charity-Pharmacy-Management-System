import sys
from PyQt6.QtWidgets import QApplication
from main import MainWindow

def test_init():
    try:
        app = QApplication(sys.argv)
        window = MainWindow()
        print("SUCCESS: MainWindow and all screens initialized successfully with 0 errors!")
    except Exception as e:
        print("FAIL: Runtime error during UI initialization:", e)
        sys.exit(1)

if __name__ == "__main__":
    test_init()
