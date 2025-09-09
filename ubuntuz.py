import requests
import os
import hashlib
from urllib.parse import urlparse

def get_filename_from_url(url):
    """Extract filename from URL or generate one if missing."""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    if not filename:  # No filename in URL
        filename = "https://images.pexels.com/photos/33189500/pexels-photo-33189500.jpeg"
    return filename

def get_file_hash(content):
    """Generate a hash of the file content to check duplicates."""
    return hashlib.md5(content).hexdigest()

def fetch_image(url, save_dir, existing_hashes):
    try:
        # Fetch the image with timeout
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()  # Raise exception for bad HTTP codes

        # Check headers for content-type
        content_type = response.headers.get("Content-Type", "")
        if "image" not in content_type:
            print(f"✗ Skipping: {url} (Not an image, content-type={content_type})")
            return

        # Check for duplicate by content hash
        content = response.content
        file_hash = get_file_hash(content)
        if file_hash in existing_hashes:
            print(f"✗ Skipping duplicate image from: {url}")
            return
        existing_hashes.add(file_hash)

        # Extract filename
        filename = get_filename_from_url(url)
        filepath = os.path.join(save_dir, filename)

        # Prevent overwriting duplicates with same filename
        base, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(filepath):
            filename = f"{base}_{counter}{ext}"
            filepath = os.path.join(save_dir, filename)
            counter += 1

        # Save the image
        with open(filepath, "wb") as f:
            f.write(content)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ An error occurred: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    # Create directory if it doesn't exist
    save_dir = "Fetched_Images"
    os.makedirs(save_dir, exist_ok=True)

    # Get URLs from user (support multiple, comma-separated)
    urls = input("Please enter one or more image URLs (comma-separated): ").split(",")

    # Trim whitespace from each URL
    urls = [u.strip() for u in urls if u.strip()]

    existing_hashes = set()

    for url in urls:
        fetch_image(url, save_dir, existing_hashes)

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
