import os
import requests
import subprocess
import shutil
from bs4 import BeautifulSoup
from urllib.parse import urlparse

# --- Conf. ---
YT_PLAYLIST = "https://www.youtube.com/playlist?list=PLUl4u3cNGP62A-ynp6v6-LGBCzeH3VAQB"
MIT_SOURCE_PAGE = "https://ocw.mit.edu/courses/6-100l-introduction-to-cs-and-programming-using-python-fall-2022/resources/lecture-videos/"
BASE_URL = "https://ocw.mit.edu"
OUTPUT_DIR = "courses/6-100l-introduction-to-cs-and-programming-using-python-fall-2022/"

#MANUAL_FFMPEG_PATH = r"C:\ffmpeg\bin" 
MANUAL_FFMPEG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ffmpeg", "bin")
print(f"Checking FFmpeg at: {MANUAL_FFMPEG_PATH}")

def get_ffmpeg_command():
    """Checks if FFmpeg is in System Environment or in Manuel Path"""
    if shutil.which("ffmpeg"):
        return None  # Already in System Environment, No need for additional parameter
    
    # Manuel path check
    ffmpeg_exe = os.path.join(MANUAL_FFMPEG_PATH, "ffmpeg.exe")
    if os.path.exists(ffmpeg_exe):
        print(f"[*] FFmpeg found at manual path: {MANUAL_FFMPEG_PATH}")
        return MANUAL_FFMPEG_PATH
    
    return "NOT_FOUND"

def get_mit_filenames():
    print("[1/3] Fetching original filenames from MIT...")
    try:
        response = requests.get(MIT_SOURCE_PAGE, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        names = [os.path.basename(urlparse(a['href']).path) 
                 for a in soup.find_all('a', class_='resource-thumbnail', href=True) 
                 if a['href'].endswith('.mp4')]
        return names
    except Exception as e:
        print(f"Error: {e}")
        return []

def download_videos(names):
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    ffmpeg_loc = get_ffmpeg_command()
    if ffmpeg_loc == "NOT_FOUND":
        print("\n[!] WARNING: FFmpeg was not found in System Path or Manual Path!")
        print("[!] High-quality videos cannot be merged. Please check MANUAL_FFMPEG_PATH.")

    print(f"[2/3] Found {len(names)} targets. Starting download...")

    for i, target_name in enumerate(names, 1):
        local_path = os.path.join(OUTPUT_DIR, target_name)
        
        if os.path.exists(local_path):
            print(f"  [Skip] {target_name} already exists.")
            continue

        print(f"\n[Processing {i}/{len(names)}] Target: {target_name}")
        
        # yt-dlp komutunu oluştur
        command = [
            'yt-dlp',
            '-f', 'bv[ext=mp4]+ba[ext=m4a]/b[ext=mp4] / best',
            '--playlist-items', str(i),
            '-o', local_path,
            '--no-overwrites',
            '--merge-output-format', 'mp4',
            YT_PLAYLIST
        ]

        # Eğer FFmpeg manuel yoldaysa komuta ekle
        if ffmpeg_loc and ffmpeg_loc != "NOT_FOUND":
            command.insert(1, '--ffmpeg-location')
            command.insert(2, ffmpeg_loc)

        try:
            subprocess.run(command, check=True)
            print(f"  [Success] Saved: {target_name}")
        except subprocess.CalledProcessError:
            print(f"  [Error] Could not download index {i}.")

if __name__ == "__main__":
    mit_names = get_mit_filenames()
    if mit_names:
        download_videos(mit_names)
    else:
        print("No filenames found.")