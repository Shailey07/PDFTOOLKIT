# Core module - Convert images to PDF
import os
import io
import img2pdf
from PIL import Image


# img2pdf cannot handle RGBA / palette-mode images — convert them first.
_NEEDS_CONVERSION = {"RGBA", "LA", "P", "1", "CMYK"}


def _to_rgb_bytes(image_path: str) -> bytes | None:
    """
    Return JPEG bytes of *image_path* if it needs mode-conversion,
    otherwise return None (meaning img2pdf can handle it directly).
    """
    with Image.open(image_path) as img:
        if img.mode in _NEEDS_CONVERSION:
            rgb = img.convert("RGB")
            buf = io.BytesIO()
            rgb.save(buf, format="JPEG", quality=92)
            return buf.getvalue()
    return None  # img2pdf-compatible as-is


class ImageToPDF:
    def convert(
        self,
        image_paths: list[str],
        output_path: str,
    ) -> tuple[bool, str]:
        """Convert one or more images to a single PDF."""
        if not image_paths:
            return False, "No images selected."

        # Split into "needs conversion" vs "pass directly"
        valid_paths: list[str]  = []
        converted:   list[bytes] = []

        for path in image_paths:
            if not os.path.exists(path):
                continue  # silently skip missing files

            try:
                blob = _to_rgb_bytes(path)
            except Exception as e:
                return False, f"Could not open image '{os.path.basename(path)}': {e}"

            valid_paths.append(path)
            converted.append(blob)   # None means use the original path

        if not valid_paths:
            return False, "No valid image files found."

        try:
            # Build the list img2pdf will receive:
            # either raw bytes (converted) or the file path (compatible).
            sources: list[str | bytes] = [
                blob if blob is not None else path
                for path, blob in zip(valid_paths, converted)
            ]

            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            with open(output_path, "wb") as fh:
                fh.write(img2pdf.convert(sources))

            skipped = len(image_paths) - len(valid_paths)
            msg = f"Converted {len(valid_paths)} image(s) to PDF successfully!"
            if skipped:
                msg += f"  ({skipped} file(s) skipped — not found)"

            return True, msg

        except Exception as e:
            return False, f"Conversion failed: {e}"