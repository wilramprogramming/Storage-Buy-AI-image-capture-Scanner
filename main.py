import cv2
import pytesseract
from pyzbar import pyzbar

def read_barcodes(image):
    """Try to detect and decode barcodes in the image."""
    barcodes = pyzbar.decode(image)
    results = []
    for barcode in barcodes:
        barcode_data = barcode.data.decode('utf-8')
        barcode_type = barcode.type
        results.append((barcode_data, barcode_type))
    return results


def extract_text(image):
    """Extract visible text using OCR."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray = cv2.bilateralFilter(gray, 11, 17, 17)
    text = pytesseract.image_to_string(gray)
    return text.strip()


def find_sku_or_name(text):
    """Simple keyword-based lookup for SKU or product name."""
    text_lines = [line.strip() for line in text.split('\n') if line.strip()]

    sku = None
    name = None

    for line in text_lines:
        # Very simple heuristics — can be customized
        if "sku" in line.lower():
            sku = line
        elif any(word in line.lower() for word in ["product", "item", "name"]): #no ware for the program to kno the exact
            name = line
        elif len(line) > 3 and not sku and not name:
            # fallback: assume it could be the product name
            name = line

    return sku, name


def main(image_path=None):
    # Load from camera if no image path given
    if image_path is None:
        cap = cv2.VideoCapture(0)
        ret, frame = cap.read()
        cap.release()
        if not ret:
            print("Failed to capture image from camera.")
            return
        image = frame
    else:
        image = cv2.imread(image_path)
        if image is None:
            print("Could not load image file.")
            return

    print("🔍 Scanning for barcodes...")
    barcodes = read_barcodes(image)
    if barcodes:
        for data, btype in barcodes:
            print(f" Barcode found: {data} (Type: {btype})")
        return

    print("No barcodes found. Trying OCR for SKU or name...")
    text = extract_text(image)
    sku, name = find_sku_or_name(text)

    if sku:
        print(f"SKU found: {sku}")
    elif name:
        print(f"Product name found: {name}")
    else:
        print("No barcode, SKU, or product name detected.")


if __name__ == "__main__":
    # You can pass an image file like:
    # main('sample_pallet.jpg')
    main()