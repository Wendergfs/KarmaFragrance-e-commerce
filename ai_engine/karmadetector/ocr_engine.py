import pytesseract
import re

class PerfumeOCR:
    def read_text(self, image):
        text = pytesseract.image_to_string(
            image,
            config="--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 "
        )

        # nettoyage OCR
        text = text.upper()
        text = re.sub(r"[^A-Z0-9 ]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()

        return text
