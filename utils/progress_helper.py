# Utility module - Progress bar helper for long-running operations
from tkinter import ttk

class ProgressHelper:
    def __init__(self, parent):
        self.progress = ttk.Progressbar(parent, mode='indeterminate')
    
    def start(self):
        self.progress.start()
    
    def stop(self):
        self.progress.stop()
    
    def pack(self, **kwargs):
        self.progress.pack(**kwargs)