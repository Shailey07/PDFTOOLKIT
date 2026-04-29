# Core module - Compress PDF files
import os
import pypdf
# Quality → compression aggressiveness
_QUALITY_MAP = {
    "low":    True,   # aggressive stream compression
    "medium": True,
    "high":   False,  # light compression, preserve quality
}
class PDFCompressor:
    def compress(
        self,
        input_path: str,
        output_path: str,
        quality: str = "medium",
    ) -> tuple[bool, str]:
        """
        Compress *input_path* and write result to *output_path*.

        'quality' refers to output quality (not compression ratio):
          - high   → minimal compression, best quality
          - medium → balanced
          - low    → maximum compression, smaller file
        """
        if not os.path.exists(input_path):
            return False, f"File not found: {input_path}"

        try:
            reader = pypdf.PdfReader(input_path)
            writer = pypdf.PdfWriter()

            # Clone every page into the writer
            for page in reader.pages:
                writer.add_page(page)

            # Copy document metadata
            if reader.metadata:
                writer.add_metadata(dict(reader.metadata))

            # Apply stream compression based on quality level
            compress_streams = quality.lower() in ("low", "medium")
            if compress_streams:
                for page in writer.pages:
                    page.compress_content_streams()   # zlib-compress page streams

            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            with open(output_path, "wb") as fh:
                writer.write(fh)

            original_size   = os.path.getsize(input_path)
            compressed_size = os.path.getsize(output_path)

            if original_size == 0:
                return False, "Input file is empty."

            reduction = (original_size - compressed_size) / original_size * 100

            if compressed_size >= original_size:
                # PDF was already well-compressed — report honestly
                msg = (
                    f"File saved ({compressed_size / 1024:.1f} KB).  "
                    "No further size reduction possible — PDF is already optimised."
                )
            else:
                msg = (
                    f"Compressed successfully!  "
                    f"Size reduced by {reduction:.1f}%  "
                    f"({original_size // 1024} KB → {compressed_size // 1024} KB)"
                )
            return True, msg
        except pypdf.errors.PdfReadError as e:
            return False, f"Could not read PDF: {e}"
        except Exception as e:
            return False, f"Compression failed: {e}"