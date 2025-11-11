from PIL import Image, ImageOps
import qrcode
import io

def embed_in_blue_channel(cover_image: Image.Image, secret_data: str) -> Image.Image:
    """
    Generates a SQUARE QR code and embeds it into the CENTER of the
    blue channel of the cover_image, without stretching the QR or
    altering the cover_image's dimensions.
    """
    # Ensure cover is RGB
    cover_image = cover_image.convert('RGB')
    width, height = cover_image.size
    
    # 1. Generate the (square) QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(secret_data)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert('L')
    
    # 2. *** NEW LOGIC: "Square QR inside Original Dimensions" ***
    
    # Find the smallest dimension of the cover art
    min_dim = min(width, height)
    
    # Resize the square QR to fit that smallest dimension
    qr_img_resized = qr_img.resize((min_dim, min_dim), Image.Resampling.NEAREST)
    
    # 3. Create a new blue channel canvas that is all black
    #    and has the *same dimensions* as the original cover art.
    blue_channel_canvas = Image.new('L', (width, height), 0) # 0 = black
    
    # 4. Calculate coordinates to paste the square QR into the center
    paste_x = (width - min_dim) // 2
    paste_y = (height - min_dim) // 2
    
    # 5. Paste the square QR onto the black canvas
    blue_channel_canvas.paste(qr_img_resized, (paste_x, paste_y))
    
    # 6. Split the original cover art
    r, g, b = cover_image.split()
    
    # 7. Merge, replacing the blue channel with our new canvas
    final_art = Image.merge('RGB', (r, g, blue_channel_canvas))
    
    return final_art

def extract_blue_channel(art_image: Image.Image) -> Image.Image:
    """
    Extracts the blue channel from a CryptoCanvas image to reveal the
    hidden, centered, and perfectly square QR code.
    """
    # Ensure image is RGB
    art_image = art_image.convert('RGB')
    
    # 1. Split the image into its channels
    r, g, b = art_image.split()
    
    # 2. 'b' is the black-and-white QR code,
    #    now perfectly square and centered.
    return b