import qrcode
from pyzbar.pyzbar import decode
from PIL import Image

# ---------------- Generate QR Code ----------------
def generate_qr_code(data, filename):
    """
    Generates a QR code image for the given data and saves it to filename.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(filename)

# ---------------- Decode QR Code ----------------
def decode_qr_code(filepath):
    """
    Decodes a QR code image file and returns the data as a string.
    Returns None if the QR code cannot be read.
    """
    try:
        img = Image.open(filepath)
        decoded = decode(img)
        if decoded:
            return decoded[0].data.decode("utf-8")
        else:
            return None
    except Exception as e:
        print("Error decoding QR code:", e)
        return None
