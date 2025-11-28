import os
import fitz  # PyMuPDF
from PIL import Image


def extract_image_pages(pdf_path, output_folder, dpi=150):
    os.makedirs(output_folder, exist_ok=True)
    doc = fitz.open(pdf_path)

    for page_num, page in enumerate(doc, start=1):
        if not page.get_images(full=True):
            continue  # Skip pages without images

        pix = page.get_pixmap(dpi=dpi)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img_filename = f"page_{page_num}.jpg"
        img.save(os.path.join(output_folder, img_filename))
        print(f"Saved {img_filename}")


# === USAGE ===
pdf_file = "Data/qatar_test_doc.pdf"  # Your PDF file
output_folder = "pages_with_images"  # Folder to save images

extract_image_pages(pdf_file, output_folder)
