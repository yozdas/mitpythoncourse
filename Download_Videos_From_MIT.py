import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

# Optional: Progress bar
try:
    from tqdm import tqdm
except ImportError:
    tqdm = None

# Configuration
BASE_URL = "https://ocw.mit.edu"
SOURCE_PAGE = "https://ocw.mit.edu/courses/6-100l-introduction-to-cs-and-programming-using-python-fall-2022/resources/lecture-videos/"
OUTPUT_DIR = "courses/6-100l-introduction-to-cs-and-programming-using-python-fall-2022/"

def download_file(session, url, filename):
    local_path = os.path.join(OUTPUT_DIR, filename)
    
    # Resume logic: Skip if file already exists
    if os.path.exists(local_path):
        print(f"  [Skipping] {filename} already exists.")
        return

    try:
        response = session.get(url, stream=True, timeout=30)
        response.raise_for_status()
        total_size = int(response.headers.get('content-length', 0))
        
        print(f"  [Downloading] {filename}...")
        
        with open(local_path, 'wb') as f:
            if tqdm:
                with tqdm(desc=filename, total=total_size, unit='iB', unit_scale=True, unit_divisor=1024) as bar:
                    for chunk in response.iter_content(chunk_size=8192):
                        size = f.write(chunk)
                        bar.update(size)
            else:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
        print(f"  [Success] Finished: {filename}")
        
    except Exception as e:
        print(f"  [Error] Failed to download {filename}: {e}")
        if os.path.exists(local_path):
            os.remove(local_path) # Remove partial file on failure

def main():
    # Ensure directory exists
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    print("Scanning for direct video links...")
    
    # Set up session with headers
    session = requests.Session()
    session.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})

    try:
        response = session.get(SOURCE_PAGE)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        # Locate direct .mp4 links in 'resource-thumbnail' anchors
        video_tasks = []
        for a in soup.find_all('a', class_='resource-thumbnail', href=True):
            href = a['href']
            if href.endswith('.mp4'):
                full_url = BASE_URL + href
                # Clean filename from path
                filename = os.path.basename(urlparse(href).path)
                video_tasks.append((full_url, filename))

        if not video_tasks:
            print("No video links found. The page structure might have changed.")
            return

        print(f"Found {len(video_tasks)} direct video files.\n")

        for url, name in video_tasks:
            download_file(session, url, name)

    except Exception as e:
        print(f"Critical Error: {e}")

if __name__ == "__main__":
    main()