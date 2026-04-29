# UI module - Main application window (Premium Redesign)
import tkinter as tk
from tkinter import ttk
import os
from ui.tabs import PDFTabs

class PDFToolboxApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PDF Toolbox Pro")
        self.root.geometry("1100x750")
        self.root.minsize(950, 650)
        self.root.configure(bg='#0d0d0f')

        self._setup_styles()
        self._create_header()
        self.tabs = PDFTabs(self.root)
        self._create_footer()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')

        # Notebook styles
        style.configure('Premium.TNotebook',
                        background='#0d0d0f',
                        borderwidth=0,
                        tabmargins=[0, 0, 0, 0])
        style.configure('Premium.TNotebook.Tab',
                        background='#141416',
                        foreground='#5a5a6a',
                        font=('Georgia', 9, 'bold'),
                        padding=[22, 10],
                        borderwidth=0)
        style.map('Premium.TNotebook.Tab',
                  background=[('selected', '#0d0d0f'), ('active', '#1c1c20')],
                  foreground=[('selected', '#c9a84c'), ('active', '#8a8a9a')])

        # Progressbar
        style.configure('Gold.Horizontal.TProgressbar',
                        troughcolor='#1c1c20',
                        background='#c9a84c',
                        borderwidth=0,
                        thickness=3)

        # Combobox
        style.configure('Premium.TCombobox',
                        fieldbackground='#1c1c20',
                        background='#1c1c20',
                        foreground='#e8e8e0',
                        arrowcolor='#c9a84c',
                        borderwidth=0,
                        selectbackground='#2a2a30',
                        selectforeground='#e8e8e0')
        style.map('Premium.TCombobox',
                  fieldbackground=[('readonly', '#1c1c20')],
                  foreground=[('readonly', '#e8e8e0')])

    def _create_header(self):
        header = tk.Frame(self.root, bg='#0d0d0f', height=90)
        header.pack(fill='x')
        header.pack_propagate(False)

        # Left accent line
        accent_bar = tk.Frame(header, bg='#c9a84c', width=3)
        accent_bar.pack(side='left', fill='y', padx=(30, 0), pady=20)

        text_block = tk.Frame(header, bg='#0d0d0f')
        text_block.pack(side='left', padx=18, pady=15)

        tk.Label(text_block,
                 text="PDF TOOLBOX",
                 font=('Georgia', 22, 'bold'),
                 bg='#0d0d0f', fg='#e8e8e0').pack(anchor='w')

        # FIXED: Removed letterSpacing, using spaces instead
        tk.Label(text_block,
                 text="P R O F E S S I O N A L   E D I T I O N",
                 font=('Courier', 8),
                 bg='#0d0d0f', fg='#c9a84c').pack(anchor='w')

        # Right side badges
        right_frame = tk.Frame(header, bg='#0d0d0f')
        right_frame.pack(side='right', padx=30, pady=25)

        for badge_text in ["MERGE", "COMPRESS", "CONVERT"]:
            badge = tk.Label(right_frame,
                             text=badge_text,
                             font=('Courier', 7, 'bold'),
                             bg='#1c1c20',
                             fg='#c9a84c',
                             padx=8, pady=4,
                             relief='flat')
            badge.pack(side='left', padx=3)

        # Thin gold separator line
        sep = tk.Frame(self.root, bg='#c9a84c', height=1)
        sep.pack(fill='x')

        # Sub-separator
        sep2 = tk.Frame(self.root, bg='#1c1c20', height=1)
        sep2.pack(fill='x')

    def _create_footer(self):
        sep = tk.Frame(self.root, bg='#1c1c20', height=1)
        sep.pack(fill='x', side='bottom')

        footer = tk.Frame(self.root, bg='#0d0d0f', height=36)
        footer.pack(fill='x', side='bottom')
        footer.pack_propagate(False)

        tk.Label(footer,
                 text="● READY",
                 font=('Courier', 8),
                 bg='#0d0d0f', fg='#4caf78').pack(side='left', padx=20, pady=10)

        tk.Label(footer,
                 text="PDF TOOLBOX PRO  ·  Built with Python",
                 font=('Courier', 8),
                 bg='#0d0d0f', fg='#3a3a4a').pack(side='right', padx=20, pady=10)

    def run(self):
        self.root.mainloop()