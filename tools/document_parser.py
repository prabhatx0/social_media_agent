import os
import fitz  # PyMuPDF library

def parse_pdf(file_path: str, save_folder: str = 'images') -> tuple[str, list[str]]:
    """
    Parses a PDF document to extract its text and embedded images.

    Args:
        file_path (str): The local path to the PDF file.
        save_folder (str): The folder where extracted images will be saved.

    Returns:
        A tuple containing:
        - The extracted text content of the PDF (str).
        - A list of local file paths to the extracted images (list[str]).
    """
    print(f" Parsing PDF: {file_path}")
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return "", []

    try:
        # Create the save folder if it doesn't exist
        os.makedirs(save_folder, exist_ok=True)

        doc = fitz.open(file_path)
        full_text = []
        image_paths = []

        # --- 1. Extract Text from each page ---
        for page_num, page in enumerate(doc):
            full_text.append(page.get_text())

        # --- 2. Extract Images from the document ---
        for page_num in range(len(doc)):
            image_list = doc.get_page_images(page_num)
            for img_index, img in enumerate(image_list):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                
                # Get image extension and construct a filename
                image_ext = base_image["ext"]
                image_name = f"pdf_p{page_num+1}_img{img_index+1}.{image_ext}"
                local_img_path = os.path.join(save_folder, image_name)

                # Save the image
                with open(local_img_path, "wb") as f:
                    f.write(image_bytes)
                image_paths.append(local_img_path)
                print(f"  Extracted image: {local_img_path}")
        
        doc.close()
        return "\n".join(full_text), image_paths

    except Exception as e:
        print(f"Error parsing PDF {file_path}: {e}")
        return "", []