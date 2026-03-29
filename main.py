import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Soundwave")
    
    # Relying entirely on PySide6's macOS native integration for system themes 
    # as per user request to "Use MacOS system theme".
    
    icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.png")
    app_icon = QIcon(icon_path)
    app.setWindowIcon(app_icon)
    
    window = MainWindow()
    window.setWindowIcon(app_icon)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
