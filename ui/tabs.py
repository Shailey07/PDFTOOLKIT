# UI module - Tabbed interface (Premium Redesign)
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from core import PDFMerger, PDFCompressor, ImageToPDF, TxtToPDF

# ── Palette ────────────────────────────────────────────────────────────────────
BG         = '#0d0d0f'   # deepest background
SURFACE    = '#141416'   # cards / panels
SURFACE2   = '#1c1c20'   # inputs / inner areas
BORDER     = '#2a2a32'   # subtle borders
TEXT_PRI   = '#e8e8e0'   # primary text
TEXT_SEC   = '#6a6a7a'   # muted text
GOLD       = '#c9a84c'   # accent gold
GOLD_DIM   = '#7a6030'   # dimmed gold
GREEN      = '#4caf78'   # success
RED        = '#c9544c'   # danger
BLUE       = '#5a8fc9'   # info / action
# ───────────────────────────────────────────────────────────────────────────────


def _entry(parent, width=32, textvariable=None):
    """Styled flat entry."""
    e = tk.Entry(parent, width=width,
                 bg=SURFACE2, fg=TEXT_PRI,
                 insertbackground=GOLD,
                 relief='flat',
                 font=('Courier', 10),
                 highlightthickness=1,
                 highlightbackground=BORDER,
                 highlightcolor=GOLD)
    if textvariable:
        e.config(textvariable=textvariable)
    return e


def _label(parent, text, size=9, color=TEXT_SEC, bold=False, font_family='Courier'):
    weight = 'bold' if bold else 'normal'
    return tk.Label(parent, text=text,
                    font=(font_family, size, weight),
                    bg=parent['bg'] if isinstance(parent, (tk.Frame, tk.LabelFrame)) else BG,
                    fg=color)


def _section_title(parent, text):
    frame = tk.Frame(parent, bg=parent['bg'])
    frame.pack(fill='x', pady=(18, 8))
    tk.Frame(frame, bg=GOLD, width=18, height=2).pack(side='left', pady=6, padx=(0, 8))
    tk.Label(frame, text=text.upper(),
             font=('Georgia', 9, 'bold'),
             bg=parent['bg'], fg=GOLD).pack(side='left')


class _PremiumButton(tk.Frame):
    """Custom button with hover animation."""

    STYLES = {
        'primary':   {'bg': GOLD,    'fg': '#0d0d0f', 'hover': '#e0bd6a'},
        'danger':    {'bg': RED,     'fg': TEXT_PRI,  'hover': '#e06060'},
        'secondary': {'bg': SURFACE2,'fg': TEXT_PRI,  'hover': BORDER},
        'ghost':     {'bg': SURFACE, 'fg': TEXT_SEC,  'hover': SURFACE2},
    }

    def __init__(self, parent, text, command, kind='primary', width=None, padx=14, pady=7):
        s = self.STYLES.get(kind, self.STYLES['primary'])
        super().__init__(parent, bg=s['bg'], cursor='hand2')

        kw = dict(font=('Courier', 8, 'bold'), padx=padx, pady=pady)
        if width:
            kw['width'] = width

        self._lbl = tk.Label(self, text=text, bg=s['bg'], fg=s['fg'], **kw)
        self._lbl.pack()

        self._bg    = s['bg']
        self._hover = s['hover']
        self._fg    = s['fg']
        self._cmd   = command

        for w in (self, self._lbl):
            w.bind('<Enter>',  self._on_enter)
            w.bind('<Leave>',  self._on_leave)
            w.bind('<Button-1>', self._on_click)

    def _on_enter(self, _=None):
        self.config(bg=self._hover)
        self._lbl.config(bg=self._hover)

    def _on_leave(self, _=None):
        self.config(bg=self._bg)
        self._lbl.config(bg=self._bg)

    def _on_click(self, _=None):
        self._cmd()


class _Card(tk.Frame):
    """Raised surface card with optional title."""

    def __init__(self, parent, title=None, **kw):
        kw.setdefault('bg', SURFACE)
        kw.setdefault('relief', 'flat')
        kw.setdefault('highlightthickness', 1)
        kw.setdefault('highlightbackground', BORDER)
        super().__init__(parent, **kw)

        if title:
            hdr = tk.Frame(self, bg=SURFACE2)
            hdr.pack(fill='x')
            tk.Label(hdr, text=title.upper(),
                     font=('Courier', 8, 'bold'),
                     bg=SURFACE2, fg=GOLD,
                     pady=8, padx=14).pack(side='left')
            tk.Frame(self, bg=BORDER, height=1).pack(fill='x')


class _StyledListbox(tk.Frame):
    """Listbox with scrollbar, styled."""

    def __init__(self, parent, height=10, **kw):
        super().__init__(parent, bg=SURFACE, highlightthickness=0)
        self.pack_propagate(True)

        sb = tk.Scrollbar(self, orient='vertical',
                          bg=SURFACE2, troughcolor=SURFACE,
                          relief='flat', width=8, bd=0)
        sb.pack(side='right', fill='y')

        self.listbox = tk.Listbox(self,
                                  height=height,
                                  bg=SURFACE2,
                                  fg=TEXT_PRI,
                                  selectbackground=GOLD_DIM,
                                  selectforeground=GOLD,
                                  font=('Courier', 9),
                                  relief='flat',
                                  bd=0,
                                  activestyle='none',
                                  highlightthickness=0,
                                  yscrollcommand=sb.set,
                                  **kw)
        self.listbox.pack(side='left', fill='both', expand=True)
        sb.config(command=self.listbox.yview)


# ══════════════════════════════════════════════════════════════════════════════
class PDFTabs:
    def __init__(self, parent):
        self.parent = parent

        # Style notebook tabs
        style = ttk.Style()
        style.configure('Premium.TNotebook', background=BG, borderwidth=0)
        style.configure('Premium.TNotebook.Tab',
                        background=SURFACE, foreground=TEXT_SEC,
                        font=('Courier', 8, 'bold'), padding=[20, 9])
        style.map('Premium.TNotebook.Tab',
                  background=[('selected', BG), ('active', SURFACE2)],
                  foreground=[('selected', GOLD), ('active', TEXT_PRI)])

        self.notebook = ttk.Notebook(parent, style='Premium.TNotebook')
        self.notebook.pack(fill='both', expand=True, padx=0, pady=0)

        # Backends
        self.merger          = PDFMerger()
        self.compressor      = PDFCompressor()
        self.image_converter = ImageToPDF()
        self.txt_converter   = TxtToPDF()

        # State
        self.merge_files = []
        self.image_files = []

        self._build_merge_tab()
        self._build_compress_tab()
        self._build_image_tab()
        self._build_txt_tab()

    # ── Progress helpers ────────────────────────────────────────────────────

    def _make_progress(self, parent):
        pb = ttk.Progressbar(parent, mode='indeterminate', length=300,
                             style='Gold.Horizontal.TProgressbar')
        pb.pack(pady=(0, 16))
        return pb

    # ─────────────────────────────────────────────────────────────────────────
    # MERGE TAB
    # ─────────────────────────────────────────────────────────────────────────
    def _build_merge_tab(self):
        tab = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(tab, text="  MERGE PDF  ")

        inner = tk.Frame(tab, bg=BG)
        inner.pack(fill='both', expand=True, padx=24, pady=20)

        # ── Left column ──────────────────────────
        left = _Card(inner, title="Files to Merge")
        left.pack(side='left', fill='both', expand=True, padx=(0, 12))

        list_wrap = tk.Frame(left, bg=SURFACE, padx=12, pady=10)
        list_wrap.pack(fill='both', expand=True)

        self._merge_lb = _StyledListbox(list_wrap, height=13)
        self._merge_lb.pack(fill='both', expand=True)

        btn_row = tk.Frame(left, bg=SURFACE, pady=10)
        btn_row.pack(fill='x', padx=12)

        _PremiumButton(btn_row, "+ ADD FILES",    self._add_merge_files,   kind='primary').pack(side='left', padx=(0, 6))
        _PremiumButton(btn_row, "✕ REMOVE",       self._remove_merge_file, kind='danger').pack(side='left', padx=6)
        _PremiumButton(btn_row, "↑",              lambda: self._move_merge(-1), kind='ghost').pack(side='left', padx=4)
        _PremiumButton(btn_row, "↓",              lambda: self._move_merge(1),  kind='ghost').pack(side='left', padx=4)

        # ── Right column ─────────────────────────
        right = _Card(inner, title="Output Settings")
        right.pack(side='right', fill='y')

        rf = tk.Frame(right, bg=SURFACE, padx=20, pady=16)
        rf.pack(fill='both', expand=True)

        _label(rf, "OUTPUT FILENAME", bold=True, color=GOLD).pack(anchor='w', pady=(4, 4))
        self._merge_name = _entry(rf, width=26)
        self._merge_name.pack(anchor='w', pady=(0, 2))
        self._merge_name.insert(0, "merged_output")
        _label(rf, ".pdf extension appended automatically").pack(anchor='w', pady=(0, 18))

        _label(rf, "─" * 30, color=BORDER).pack(anchor='w', pady=6)

        _PremiumButton(rf, "  MERGE FILES  ", self._perform_merge,
                       kind='primary', width=20, pady=10).pack(pady=16)

        _label(rf, "Min. 2 files required", color=TEXT_SEC).pack()

        # Progress
        pb_wrap = tk.Frame(tab, bg=BG)
        pb_wrap.pack(side='bottom', pady=8)
        self._merge_pb = self._make_progress(pb_wrap)

    # ─────────────────────────────────────────────────────────────────────────
    # COMPRESS TAB
    # ─────────────────────────────────────────────────────────────────────────
    def _build_compress_tab(self):
        tab = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(tab, text="  COMPRESS  ")

        wrapper = tk.Frame(tab, bg=BG)
        wrapper.pack(expand=True, fill='both', padx=60, pady=30)

        card = _Card(wrapper, title="Compress PDF File")
        card.pack(fill='both', expand=True)

        body = tk.Frame(card, bg=SURFACE, padx=30, pady=24)
        body.pack(fill='both', expand=True)

        _section_title(body, "Select input file")
        row = tk.Frame(body, bg=SURFACE)
        row.pack(fill='x', pady=4)
        self._compress_path = _entry(row, width=48)
        self._compress_path.pack(side='left', padx=(0, 10))
        _PremiumButton(row, "BROWSE", self._select_compress_file,
                       kind='secondary').pack(side='left')

        _section_title(body, "Compression level")
        style = ttk.Style()
        style.configure('Premium.TCombobox',
                        fieldbackground=SURFACE2, background=SURFACE2,
                        foreground=TEXT_PRI, arrowcolor=GOLD, borderwidth=0,
                        selectbackground=SURFACE2, selectforeground=GOLD)
        self._compress_quality = ttk.Combobox(body,
                                              values=["Low", "Medium", "High"],
                                              style='Premium.TCombobox',
                                              state='readonly',
                                              width=18,
                                              font=('Courier', 10))
        self._compress_quality.set("Medium")
        self._compress_quality.pack(anchor='w', pady=4)

        tk.Frame(body, bg=BORDER, height=1).pack(fill='x', pady=20)

        _PremiumButton(body, "  COMPRESS FILE  ", self._perform_compress,
                       kind='primary', pady=10).pack(anchor='w')

        pb_wrap = tk.Frame(tab, bg=BG)
        pb_wrap.pack(side='bottom', pady=8)
        self._compress_pb = self._make_progress(pb_wrap)

    # ─────────────────────────────────────────────────────────────────────────
    # IMAGE TO PDF TAB
    # ─────────────────────────────────────────────────────────────────────────
    def _build_image_tab(self):
        tab = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(tab, text="  IMAGE → PDF  ")

        inner = tk.Frame(tab, bg=BG)
        inner.pack(fill='both', expand=True, padx=24, pady=20)

        # List card
        left = _Card(inner, title="Selected Images")
        left.pack(side='left', fill='both', expand=True, padx=(0, 12))

        list_wrap = tk.Frame(left, bg=SURFACE, padx=12, pady=10)
        list_wrap.pack(fill='both', expand=True)
        self._img_lb = _StyledListbox(list_wrap, height=13)
        self._img_lb.pack(fill='both', expand=True)

        btn_row = tk.Frame(left, bg=SURFACE, pady=10)
        btn_row.pack(fill='x', padx=12)
        _PremiumButton(btn_row, "+ ADD IMAGES", self._add_images,   kind='primary').pack(side='left', padx=(0, 6))
        _PremiumButton(btn_row, "✕ REMOVE",     self._remove_image, kind='danger').pack(side='left')

        # Output card
        right = _Card(inner, title="Output Settings")
        right.pack(side='right', fill='y')

        rf = tk.Frame(right, bg=SURFACE, padx=20, pady=16)
        rf.pack(fill='both', expand=True)

        _label(rf, "OUTPUT FILENAME", bold=True, color=GOLD).pack(anchor='w', pady=(4, 4))
        self._img_name = _entry(rf, width=26)
        self._img_name.pack(anchor='w', pady=(0, 2))
        self._img_name.insert(0, "converted_images")
        _label(rf, ".pdf extension appended automatically").pack(anchor='w', pady=(0, 18))

        tk.Frame(rf, bg=BORDER, height=1).pack(fill='x', pady=12)

        _PremiumButton(rf, "  CONVERT  ", self._perform_image_conversion,
                       kind='primary', width=20, pady=10).pack(pady=16)

        pb_wrap = tk.Frame(tab, bg=BG)
        pb_wrap.pack(side='bottom', pady=8)
        self._img_pb = self._make_progress(pb_wrap)

    # ─────────────────────────────────────────────────────────────────────────
    # TXT TO PDF TAB
    # ─────────────────────────────────────────────────────────────────────────
    def _build_txt_tab(self):
        tab = tk.Frame(self.notebook, bg=BG)
        self.notebook.add(tab, text="  TXT → PDF  ")

        wrapper = tk.Frame(tab, bg=BG)
        wrapper.pack(expand=True, fill='both', padx=60, pady=30)

        card = _Card(wrapper, title="Convert Text File to PDF")
        card.pack(fill='both', expand=True)

        body = tk.Frame(card, bg=SURFACE, padx=30, pady=24)
        body.pack(fill='both', expand=True)

        _section_title(body, "Select input .txt file")
        row = tk.Frame(body, bg=SURFACE)
        row.pack(fill='x', pady=4)
        self._txt_path = _entry(row, width=48)
        self._txt_path.pack(side='left', padx=(0, 10))
        _PremiumButton(row, "BROWSE", self._select_txt_file,
                       kind='secondary').pack(side='left')

        _section_title(body, "Output filename")
        self._txt_name = _entry(body, width=30)
        self._txt_name.pack(anchor='w', pady=4)
        self._txt_name.insert(0, "converted_text")
        _label(body, ".pdf extension appended automatically").pack(anchor='w', pady=(0, 4))

        tk.Frame(body, bg=BORDER, height=1).pack(fill='x', pady=20)

        _PremiumButton(body, "  CONVERT  ", self._perform_txt_conversion,
                       kind='primary', pady=10).pack(anchor='w')

        pb_wrap = tk.Frame(tab, bg=BG)
        pb_wrap.pack(side='bottom', pady=8)
        self._txt_pb = self._make_progress(pb_wrap)

    # ══════════════════════════════════════════════════════════════════════════
    # LOGIC — MERGE
    # ══════════════════════════════════════════════════════════════════════════
    def _add_merge_files(self):
        files = filedialog.askopenfilenames(title="Select PDF files",
                                            filetypes=[("PDF files", "*.pdf")])
        for f in files:
            if f not in self.merge_files:
                self.merge_files.append(f)
                self._merge_lb.listbox.insert(tk.END, f"  {os.path.basename(f)}")

    def _remove_merge_file(self):
        sel = self._merge_lb.listbox.curselection()
        if sel:
            i = sel[0]
            self.merge_files.pop(i)
            self._merge_lb.listbox.delete(i)

    def _move_merge(self, direction):
        sel = self._merge_lb.listbox.curselection()
        if not sel:
            return
        i = sel[0]
        j = i + direction
        if 0 <= j < len(self.merge_files):
            self.merge_files[i], self.merge_files[j] = self.merge_files[j], self.merge_files[i]
            name_i = self._merge_lb.listbox.get(i)
            name_j = self._merge_lb.listbox.get(j)
            self._merge_lb.listbox.delete(i)
            self._merge_lb.listbox.insert(i, name_j)
            self._merge_lb.listbox.delete(j)
            self._merge_lb.listbox.insert(j, name_i)
            self._merge_lb.listbox.selection_set(j)

    def _perform_merge(self):
        if len(self.merge_files) < 2:
            messagebox.showwarning("PDF Toolbox", "Please select at least 2 PDF files to merge.")
            return

        # ⭐ CRITICAL FIX: Pass the files to merger before merging
        self.merger.set_files(self.merge_files)

        name = self._merge_name.get().strip() or "merged_output"
        if not name.endswith('.pdf'):
            name += '.pdf'
        os.makedirs("output", exist_ok=True)
        out = os.path.join("output", name)

        self._merge_pb.start()
        ok, msg = self.merger.merge(out)
        self._merge_pb.stop()

        if ok:
            if messagebox.askyesno("Done", f"{msg}\n\nOpen file?"):
                os.startfile(out)
        else:
            messagebox.showerror("Error", msg)

    # ══════════════════════════════════════════════════════════════════════════
    # LOGIC — COMPRESS
    # ══════════════════════════════════════════════════════════════════════════
    def _select_compress_file(self):
        f = filedialog.askopenfilename(title="Select PDF", filetypes=[("PDF files", "*.pdf")])
        if f:
            self._compress_path.delete(0, tk.END)
            self._compress_path.insert(0, f)

    def _perform_compress(self):
        src = self._compress_path.get().strip()
        if not src or not os.path.exists(src):
            messagebox.showwarning("PDF Toolbox", "Please select a valid PDF file.")
            return
        quality = self._compress_quality.get().lower()
        out = os.path.join("output", f"compressed_{os.path.basename(src)}")
        os.makedirs("output", exist_ok=True)
        self._compress_pb.start()
        ok, msg = self.compressor.compress(src, out, quality)
        self._compress_pb.stop()
        if ok:
            if messagebox.askyesno("Done", f"{msg}\n\nOpen file?"):
                os.startfile(out)
        else:
            messagebox.showerror("Error", msg)

    # ══════════════════════════════════════════════════════════════════════════
    # LOGIC — IMAGE
    # ══════════════════════════════════════════════════════════════════════════
    def _add_images(self):
        files = filedialog.askopenfilenames(title="Select Images",
                                            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.gif")])
        for f in files:
            if f not in self.image_files:
                self.image_files.append(f)
                self._img_lb.listbox.insert(tk.END, f"  {os.path.basename(f)}")

    def _remove_image(self):
        sel = self._img_lb.listbox.curselection()
        if sel:
            i = sel[0]
            self.image_files.pop(i)
            self._img_lb.listbox.delete(i)

    def _perform_image_conversion(self):
        if not self.image_files:
            messagebox.showwarning("PDF Toolbox", "Please add at least one image.")
            return
        name = self._img_name.get().strip() or "converted_images"
        if not name.endswith('.pdf'):
            name += '.pdf'
        out = os.path.join("output", name)
        os.makedirs("output", exist_ok=True)
        self._img_pb.start()
        ok, msg = self.image_converter.convert(self.image_files, out)
        self._img_pb.stop()
        if ok:
            if messagebox.askyesno("Done", f"{msg}\n\nOpen file?"):
                os.startfile(out)
        else:
            messagebox.showerror("Error", msg)

    # ══════════════════════════════════════════════════════════════════════════
    # LOGIC — TXT
    # ══════════════════════════════════════════════════════════════════════════
    def _select_txt_file(self):
        f = filedialog.askopenfilename(title="Select Text File",
                                       filetypes=[("Text files", "*.txt")])
        if f:
            self._txt_path.delete(0, tk.END)
            self._txt_path.insert(0, f)

    def _perform_txt_conversion(self):
        src = self._txt_path.get().strip()
        if not src or not os.path.exists(src):
            messagebox.showwarning("PDF Toolbox", "Please select a valid .txt file.")
            return
        name = self._txt_name.get().strip() or "converted_text"
        if not name.endswith('.pdf'):
            name += '.pdf'
        out = os.path.join("output", name)
        os.makedirs("output", exist_ok=True)
        self._txt_pb.start()
        ok, msg = self.txt_converter.convert(src, out)
        self._txt_pb.stop()
        if ok:
            if messagebox.askyesno("Done", f"{msg}\n\nOpen file?"):
                os.startfile(out)
        else:
            messagebox.showerror("Error", msg)