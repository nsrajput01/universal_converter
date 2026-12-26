from PIL import Image
from pillow_heif import register_heif_opener

#Register HEIC/HEIF support

register_heif_opener()

def convert_image(input_path, output_path, output_format):

    try:
        with Image.open(input_path) as image:

            output_format = output_format.upper()

            if output_format in ["JPG", "JPEG"]:
                output_format = "JPEG"
                image = image.convert("RGB")

            elif output_format == "PNG":
                if image.mode not in ("RGB", "RGBA"):
                    image = image.convert("RGBA")

            elif output_format == "WEBP":
                image = image.convert("RGBA")

            elif output_format == "BMP":
                image = image.convert("RGB")

            elif output_format == "TIFF":
                image = image.convert("RGB")

            image.save(output_path, format=output_format)

        return True, "Image converted successfully!"

    except Exception as error:
        return False, str(error)
    