# Core module - Convert text files to PDF
import os
from fpdf import FPDF

# Page margins (mm)
_MARGIN   = 15
_LINE_H   = 6   # line height in mm
_FONT_SZ  = 11  # pt


class TxtToPDF:
    def convert(self, txt_path: str, output_path: str) -> tuple[bool, str]:
        """Convert a UTF-8 text file to a clean PDF."""
        if not os.path.exists(txt_path):
            return False, f"File not found: {txt_path}"

        if os.path.getsize(txt_path) == 0:
            return False, "Text file is empty."

        try:
            with open(txt_path, "r", encoding="utf-8", errors="replace") as fh:
                lines = fh.readlines()
        except Exception as e:
            return False, f"Could not read file: {e}"

        try:
            pdf = FPDF()
            pdf.set_margins(_MARGIN, _MARGIN, _MARGIN)
            pdf.set_auto_page_break(auto=True, margin=_MARGIN)
            pdf.add_page()

            # Use built-in Courier (mono) — no external font needed
            pdf.set_font("Courier", size=_FONT_SZ)

            usable_width = pdf.w - 2 * _MARGIN

            for raw_line in lines:
                # Preserve intentional blank lines
                line = raw_line.rstrip("\n\r")

                # Sanitise to latin-1 (fpdf1 core fonts limitation)
                safe_line = line.encode("latin-1", errors="replace").decode("latin-1")

                if safe_line.strip() == "":
                    # Blank line → small vertical gap
                    pdf.ln(_LINE_H)
                else:
                    # multi_cell wraps long lines automatically
                    pdf.multi_cell(usable_width, _LINE_H, txt=safe_line, align="L")

            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            pdf.output(output_path)

            page_count = pdf.page
            return (
                True,
                f"Converted '{os.path.basename(txt_path)}' to PDF!  "
                f"({page_count} page{'s' if page_count != 1 else ''})",
            )

        except Exception as e:
            return False, f"Conversion failed: {e}"