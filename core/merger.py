# Core module - Merge multiple PDF files into one
import os

# Try different import methods for compatibility
try:
    from pypdf import PdfMerger
except ImportError:
    try:
        from PyPDF2 import PdfMerger
    except ImportError:
        from PyPDF4 import PdfMerger


class PDFMerger:
    """
    Holds a list of PDF paths and merges them on demand.
    """

    def __init__(self):
        self.pdf_files: list[str] = []

    def set_files(self, file_list: list[str]) -> None:
        """Replace the internal file list."""
        self.pdf_files = list(file_list)

    def add_pdf(self, pdf_path: str) -> bool:
        """Add a single PDF file."""
        if os.path.exists(pdf_path) and pdf_path not in self.pdf_files:
            self.pdf_files.append(pdf_path)
            return True
        return False

    def clear(self) -> None:
        self.pdf_files.clear()

    def get_file_count(self) -> int:
        return len(self.pdf_files)

    def merge(self, output_path: str) -> tuple[bool, str]:
        """Merge all tracked PDFs into output_path."""
        if len(self.pdf_files) < 2:
            return False, "Need at least 2 PDF files to merge."

        missing = [p for p in self.pdf_files if not os.path.exists(p)]
        if missing:
            names = ", ".join(os.path.basename(p) for p in missing)
            return False, f"File(s) not found: {names}"

        try:
            merger = PdfMerger()
            for path in self.pdf_files:
                merger.append(path)

            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            with open(output_path, "wb") as fh:
                merger.write(fh)
            merger.close()

            # Verify output
            try:
                from pypdf import PdfReader
                reader = PdfReader(output_path)
                page_count = len(reader.pages)
            except:
                page_count = "unknown"

            return True, f"Merged {len(self.pdf_files)} files successfully! ({page_count} pages total)"

        except Exception as e:
            return False, f"Merge failed: {e}"