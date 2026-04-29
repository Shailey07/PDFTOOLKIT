# Utility module - File handling and dialogs
import os
import tkinter as tk
from tkinter import filedialog

class FileHelper:
    @staticmethod
    def select_file(title, filetypes):
        """Open file dialog to select a file"""
        return filedialog.askopenfilename(title=title, filetypes=filetypes)
    
    @staticmethod
    def select_multiple_files(title, filetypes):
        """Open file dialog to select multiple files"""
        return filedialog.askopenfilenames(title=title, filetypes=filetypes)
    
    @staticmethod
    def save_file(title, filetypes, defaultextension):
        """Open save file dialog"""
        return filedialog.asksaveasfilename(title=title, filetypes=filetypes, defaultextension=defaultextension)
    
    @staticmethod
    def ensure_dir(directory):
        """Create directory if it doesn't exist"""
        if not os.path.exists(directory):
            os.makedirs(directory)