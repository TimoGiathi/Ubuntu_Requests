import requests
import os
from urllib.parse import urlparse
import hashlib

def get_filename(url, response):
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    if not filename or '.' not in filename:
        # Try to get extension from Content-Type
        content_type = response.headers.get('Content-Type', '')
        ext = ''
        if 'image/' in content_type:
            ext = '.' + content_type.split('/')[-1].split(';')[0]
        filename = f"downloaded_image{ext or '.jpg'}"
    return filename

def is_duplicate(filepath, content):
    if os.path.exists(filepath):
        with open(filepath, 'rb') as f:
            existing = f.read()
        return hashlib.md5(existing).digest() == hashlib.md5(content).digest()
    return False

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    urls = input("Please enter image URLs (comma separated): ").split(',')

    os.makedirs("Fetched_Images", exist_ok=True)
    downloaded = set()

    for url in map(str.strip, urls):
        if not url:
            continue
        try:
            response = requests.get(url, timeout=10, stream=True)
            response.raise_for_status()
            # Check Content-Type header
            content_type = response.headers.get('Content-Type', '')
            if not content_type.startswith('image/'):
                print(f"✗ Skipped (not an image): {url}")
                continue

            filename = get_filename(url, response)
            filepath = os.path.join("Fetched_Images", filename)

            # Prevent duplicate downloads by content hash
            content = response.content
            file_hash = hashlib.md5(content).hexdigest()
            if file_hash in downloaded or is_duplicate(filepath, content):
                print(f"✗ Duplicate image skipped: {filename}")
                continue

            with open(filepath, 'wb') as f:
                f.write(content)
            downloaded.add(file_hash)

            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")

        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error for {url}: {e}")
        except Exception as e:
            print(f"✗ An error occurred for {url}: {e}")

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
