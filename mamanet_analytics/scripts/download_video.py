"""
Download videos from YouTube for Mamanet analysis.

Usage:
    python download_video.py "https://www.youtube.com/watch?v=VIDEO_ID"
    python download_video.py "https://www.youtube.com/watch?v=VIDEO_ID" --name "game1"
    python download_video.py urls.txt  # Download multiple videos from file
"""

import argparse
import subprocess
import sys
from pathlib import Path


def check_ytdlp_installed():
    """Check if yt-dlp is installed."""
    try:
        subprocess.run(["yt-dlp", "--version"], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def install_ytdlp():
    """Install yt-dlp using pip."""
    print("Installing yt-dlp...")
    subprocess.run([sys.executable, "-m", "pip", "install", "yt-dlp"], check=True)
    print("yt-dlp installed successfully!")


def download_video(url: str, output_dir: Path, name: str = None) -> Path:
    """
    Download a video from YouTube.
    
    Args:
        url: YouTube video URL
        output_dir: Directory to save the video
        name: Optional custom name for the video
        
    Returns:
        Path to the downloaded video
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    if name:
        output_template = str(output_dir / f"{name}.%(ext)s")
    else:
        output_template = str(output_dir / "%(title)s.%(ext)s")
    
    cmd = [
        "yt-dlp",
        "-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best",
        "--merge-output-format", "mp4",
        "-o", output_template,
        "--no-playlist",
        url
    ]
    
    print(f"Downloading: {url}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"Error downloading: {result.stderr}")
        return None
    
    # Find the downloaded file
    if name:
        video_path = output_dir / f"{name}.mp4"
    else:
        # Get the actual filename from yt-dlp output
        for line in result.stdout.split('\n'):
            if 'Merging formats into' in line or 'Destination:' in line:
                # Extract filename
                parts = line.split('"')
                if len(parts) >= 2:
                    video_path = Path(parts[1])
                    break
        else:
            # Fallback: find most recent mp4 in output_dir
            mp4_files = list(output_dir.glob("*.mp4"))
            if mp4_files:
                video_path = max(mp4_files, key=lambda p: p.stat().st_mtime)
            else:
                print("Could not find downloaded video")
                return None
    
    print(f"Downloaded: {video_path}")
    return video_path


def download_from_file(file_path: Path, output_dir: Path):
    """Download multiple videos from a text file with URLs."""
    with open(file_path, 'r') as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    
    print(f"Found {len(urls)} URLs to download")
    
    for i, url in enumerate(urls, 1):
        print(f"\n[{i}/{len(urls)}] Downloading...")
        download_video(url, output_dir, name=f"game_{i:02d}")


def main():
    parser = argparse.ArgumentParser(description="Download Mamanet videos from YouTube")
    parser.add_argument("source", help="YouTube URL or path to file with URLs")
    parser.add_argument("--name", "-n", help="Custom name for the video (without extension)")
    parser.add_argument("--output", "-o", default="data/videos", 
                        help="Output directory (default: data/videos)")
    
    args = parser.parse_args()
    
    # Check/install yt-dlp
    if not check_ytdlp_installed():
        install_ytdlp()
    
    # Determine script location to find data directory
    script_dir = Path(__file__).parent.parent
    output_dir = script_dir / args.output
    
    source = Path(args.source)
    
    if source.exists() and source.is_file():
        # Download from file with multiple URLs
        download_from_file(source, output_dir)
    else:
        # Single URL
        download_video(args.source, output_dir, args.name)
    
    print(f"\n✅ Videos saved to: {output_dir}")
    print(f"\nNext step: Extract frames for annotation")
    print(f"  python scripts/extract_frames.py --video {output_dir}/video_name.mp4")


if __name__ == "__main__":
    main()
