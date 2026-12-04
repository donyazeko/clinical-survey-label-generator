"""
Clinical Survey Label Generator
Developer: Donya Zekavat
Description: Offline, privacy-first QR-code label generator for clinical study workflows.
"""
import os
import re
import tempfile
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import qrcode

MAX_ID_LENGTH = 7
MAX_URL_LENGTH = 450


def validate_inputs(subject_id: str, survey_url: str):
    """Validates inputs for length, URL scheme, and path-traversal safety."""
    if not subject_id or not subject_id.strip():
        raise ValueError("Subject ID cannot be empty.")
    if not survey_url or not survey_url.strip():
        raise ValueError("Survey URL cannot be empty.")

    clean_id = subject_id.strip()
    clean_url = survey_url.strip()

    if len(clean_id) > MAX_ID_LENGTH:
        raise ValueError(f"Subject ID is too long (Max {MAX_ID_LENGTH} characters).")
    if len(clean_url) > MAX_URL_LENGTH:
        raise ValueError(f"Survey URL is too long (Max {MAX_URL_LENGTH} characters).")

    if not (clean_url.startswith("http://") or clean_url.startswith("https://")):
        raise ValueError("Invalid Survey URL: Must start with http:// or https://")

    sanitized_id = re.sub(r'[\\/*?:"<>|]', '', clean_id)
    if not sanitized_id:
        raise ValueError("Invalid Subject ID.")

    return sanitized_id, clean_url


def get_font(font_name: str, size: int):
    """Loads system TrueType fonts (macOS / Windows / Linux) with fallback."""
    if "georgia" in font_name.lower():
        font_paths = [
            "/Library/Fonts/Georgia Italic.ttf",
            "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
            "C:\\Windows\\Fonts\\georgiai.ttf",
            "/usr/share/fonts/truetype/msttcorefonts/Georgia_Italic.ttf",
        ]
    elif "bold" in font_name.lower():
        font_paths = [
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Arial Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "C:\\Windows\\Fonts\\arialbd.ttf",
        ]
    else:
        font_paths = [
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Arial.ttf",
            "C:\\Windows\\Fonts\\arial.ttf",
        ]

    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass

    return ImageFont.load_default()


def get_secure_temp_path() -> str:
    """Uses the OS temporary directory for protected preview rendering."""
    temp_dir = tempfile.gettempdir()
    return os.path.join(temp_dir, "clinical_label_preview_tmp.png")


def generate_label(
    subject_id: str,
    survey_url: str,
    timepoint: str = "",
    width_px: int = 700,
    height_px: int = 300,
) -> str:
    """Generates a printable label image with embedded QR code."""
    valid_id, valid_url = validate_inputs(subject_id, survey_url)

    id_upper = valid_id.upper()
    if id_upper.startswith("BIO"):
        header_line1 = "Questionnaire"
        header_line2 = "Biobank Cohort"
    elif id_upper.startswith("LON"):
        header_line1 = "Questionnaire"
        header_line2 = "Longitudinal Study"
    else:
        header_line1 = "Questionnaire"
        header_line2 = "Clinical Study"

    label_img = Image.new("RGB", (width_px, height_px), color="white")
    draw = ImageDraw.Draw(label_img)

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=1,
    )
    qr.add_data(valid_url)
    qr.make(fit=True)

    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    qr_size = int(height_px * 0.90)
    qr_img = qr_img.resize((qr_size, qr_size), Image.Resampling.LANCZOS)

    qr_x = width_px - qr_size - 15
    qr_y = (height_px - qr_size) // 2
    label_img.paste(qr_img, (qr_x, qr_y))

    header_font = get_font("georgia", 34)
    id_font = get_font("bold", 46)
    tp_font = get_font("regular", 16)

    start_x = 30
    draw.text((start_x, 25), header_line1, fill="black", font=header_font)
    draw.text((start_x, 68), header_line2, fill="black", font=header_font)
    draw.text((start_x, 160), valid_id, fill="black", font=id_font)

    if id_upper.startswith("LON") and timepoint:
        draw.text((start_x, 248), f"Timepoint: {timepoint}", fill="#777777", font=tp_font)

    output_dir = "printed_labels"
    os.makedirs(output_dir, exist_ok=True)

    safe_id = re.sub(r'[\\/*?:"<>|]', '', valid_id)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    tp_suffix = f"_{timepoint}" if (id_upper.startswith("LON") and timepoint) else ""
    final_path = os.path.join(output_dir, f"label_{safe_id}{tp_suffix}_{timestamp}.png")
    label_img.save(final_path)

    temp_path = get_secure_temp_path()
    label_img.save(temp_path)

    return final_path


def cleanup_temp_files():
    """Deletes temporary preview files when closing the application."""
    try:
        temp_path = get_secure_temp_path()
        if os.path.exists(temp_path):
            os.remove(temp_path)
    except Exception:
        pass
