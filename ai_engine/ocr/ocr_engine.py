import cv2
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


class PerfumeOCR:
    def __init__(self):
        self.config = r"--oem 3 --psm 6"

    def read_text(self, image_gray):
        """
        image_gray : numpy array (grayscale)
        """
        if image_gray is None:
            return ""

        # Binarisation
        _, thresh = cv2.threshold(
            image_gray,
            0,
            255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )

        text = pytesseract.image_to_string(
            thresh,
            config=self.config
        )

        text = text.replace("\n", " ").strip()
        return text
