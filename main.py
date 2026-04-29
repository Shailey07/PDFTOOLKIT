# Main entry point for PDF Toolbox application
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui.main_window import PDFToolboxApp

if __name__ == "__main__":
    app = PDFToolboxApp()
    app.run()