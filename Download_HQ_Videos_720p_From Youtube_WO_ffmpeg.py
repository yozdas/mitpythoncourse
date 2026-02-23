import os
import requests
import subprocess
from bs4 import BeautifulSoup
from urllib.parse import urlparse

# --- Configuration ---
YT_PLAYLIST = "https://www.youtube.com/playlist?list=PLUl4u3cNGP62A-ynp6v6-LGBCzeH3VAQB"
MIT_SOURCE_PAGE = "https://ocw.mit.edu/courses/6-100l-introduction-to-cs-and-programming-using-python-fall-2022/resources/lecture-videos/"
BASE_URL = "https://ocw.mit.edu"
OUTPUT_DIR = "courses/6-100l-introduction-to-cs-and-programming-using-python-fall-2022/"

def get_mit_filenames():
    """MIT sayfasından orijinal dosya isimlerini çeker."""
    print("[1/3] Fetching original filenames from MIT...")
    try:
        response = requests.get(MIT_SOURCE_PAGE, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        names = []
        for a in soup.find_all('a', class_='resource-thumbnail', href=True):
            if a['href'].endswith('.mp4'):
                filename = os.path.basename(urlparse(a['href']).path)
                names.append(filename)
        return names
    except Exception as e:
        print(f"Error fetching MIT names: {e}")
        return []

def download_from_youtube_with_name(names):
    """YouTube'dan en yüksek kalitede indirir ve MIT ismiyle kaydeder."""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    print(f"[2/3] Found {len(names)} targets. Starting HQ download...")

    for i, target_name in enumerate(names, 1):
        local_path = os.path.join(OUTPUT_DIR, target_name)
        
        if os.path.exists(local_path):
            print(f"  [Skip] {target_name} already exists.")
            continue

        print(f"\n[Processing {i}/{len(names)}] Target: {target_name}")
        
        # Format kısmını sadeleştirdik (Error: 'm4a' hatasını çözmek için)
        command = [
            'yt-dlp',
            # 'b' harfi hem video hem sesin içinde olduğu tek dosyayı (720p'ye kadar) seçer
            '-f', 'best[ext=mp4]/best', 
            '--playlist-items', str(i), 
            '-o', local_path,           
            '--no-overwrites',
            YT_PLAYLIST
        ]
        
        try:
            subprocess.run(command, check=True)
            print(f"  [Success] Saved: {target_name}")
        except subprocess.CalledProcessError:
            print(f"  [Error] Could not download index {i}. Skipping...")

if __name__ == "__main__":
    mit_names = get_mit_filenames()
    if mit_names:
        download_from_youtube_with_name(mit_names)
        print("\n[3/3] Process finished.")
    else:
        print("No filenames found from MIT.")