import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

def scrape_website(url: str, save_folder: str = 'images') -> tuple[str, list[str]]:
    """
    Scrapes a website to extract its text and download its images.

    Args:
        url (str): The URL of the website to scrape.
        save_folder (str): The folder where downloaded images will be saved.

    Returns:
        A tuple containing:
        - The extracted text content of the website (str).
        - A list of local file paths to the downloaded images (list[str]).
    """
    print(f" Scraping website: {url}")
    try:
        # Create the save folder if it doesn't exist
        os.makedirs(save_folder, exist_ok=True)

        # Fetch the HTML content
        response = requests.get(url, timeout=15)
        response.raise_for_status()  # Raise an exception for bad status codes

        soup = BeautifulSoup(response.content, 'html.parser')

        # --- 1. Extract Text ---
        # Get all text from the body, using a newline separator and stripping whitespace
        text_content = soup.body.get_text(separator='\n', strip=True)

        # --- 2. Extract and Download Images ---
        image_paths = []
        for img_tag in soup.find_all('img'):
            img_src = img_tag.get('src')
            if not img_src:
                continue

            # Make the image URL absolute
            img_url = urljoin(url, img_src)
            
            # Get a clean filename from the URL
            img_name = os.path.basename(urlparse(img_url).path)
            if not img_name:
                img_name = "image_" + str(len(image_paths)) + ".jpg" # Generic name

            try:
                # Download the image
                img_response = requests.get(img_url, stream=True, timeout=10)
                img_response.raise_for_status()

                # Save the image to the local folder
                local_img_path = os.path.join(save_folder, img_name)
                with open(local_img_path, 'wb') as f:
                    for chunk in img_response.iter_content(8192):
                        f.write(chunk)
                image_paths.append(local_img_path)
                print(f"  Downloaded image: {local_img_path}")

            except requests.exceptions.RequestException as e:
                print(f"  Could not download image {img_url}: {e}")

        return text_content, image_paths

    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL {url}: {e}")
        return "", []