import sys
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Soundwave")
    
    # Relying entirely on PySide6's macOS native integration for system themes 
    # as per user request to "Use MacOS system theme".
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
