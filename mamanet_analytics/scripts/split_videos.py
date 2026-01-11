"""
Split long videos into shorter clips.

Usage:
    python split_videos.py --input data/videos/ --output data/clips/ --duration 10
    python split_videos.py --input data/videos/ --output data/clips/ --duration 10 --max-size 100
"""

import argparse
import subprocess
import sys
from pathlib import Path
from tqdm import tqdm


def check_ffmpeg_installed():
    """Check if ffmpeg is installed."""
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def get_video_duration(video_path: Path) -> float:
    """Get video duration in seconds using ffprobe."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(video_path)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return float(result.stdout.strip())


def get_video_size_mb(video_path: Path) -> float:
    """Get video file size in MB."""
    return video_path.stat().st_size / (1024 * 1024)


def split_video(
    video_path: Path,
    output_dir: Path,
    clip_duration: int = 10,
    max_size_mb: int = 100
) -> list:
    """
    Split a video into clips.
    
    Args:
        video_path: Path to input video
        output_dir: Directory to save clips
        clip_duration: Duration of each clip in seconds
        max_size_mb: Maximum size per clip in MB
        
    Returns:
        List of created clip paths
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Get video duration
    try:
        total_duration = get_video_duration(video_path)
    except Exception as e:
        print(f"Error getting duration for {video_path}: {e}")
        return []
    
    video_name = video_path.stem
    clips_created = []
    
    # Calculate number of clips
    num_clips = int(total_duration // clip_duration) + 1
    
    print(f"  Splitting {video_path.name} ({total_duration:.1f}s) into {num_clips} clips...")
    
    for i in range(num_clips):
        start_time = i * clip_duration
        
        # Skip if start time exceeds video duration
        if start_time >= total_duration:
            break
        
        # Output filename
        clip_name = f"{video_name}_clip_{i+1:03d}.mp4"
        clip_path = output_dir / clip_name
        
        # FFmpeg command to extract clip
        # Using CRF for quality control and limiting bitrate for size
        cmd = [
            "ffmpeg",
            "-y",  # Overwrite output
            "-ss", str(start_time),  # Start time
            "-i", str(video_path),  # Input file
            "-t", str(clip_duration),  # Duration
            "-c:v", "libx264",  # Video codec
            "-crf", "28",  # Quality (lower = better, 18-28 is good range)
            "-preset", "fast",  # Encoding speed
            "-c:a", "aac",  # Audio codec
            "-b:a", "128k",  # Audio bitrate
            "-movflags", "+faststart",  # Web optimization
            str(clip_path)
        ]
        
        result = subprocess.run(cmd, capture_output=True)
        
        if result.returncode == 0 and clip_path.exists():
            clip_size = get_video_size_mb(clip_path)
            
            # If clip is too large, re-encode with lower quality
            if clip_size > max_size_mb:
                print(f"    Clip {clip_name} is {clip_size:.1f}MB, re-encoding...")
                cmd[cmd.index("-crf") + 1] = "32"  # Lower quality
                cmd.insert(cmd.index("-c:v") + 2, "-vf")
                cmd.insert(cmd.index("-vf") + 1, "scale=1280:-2")  # Scale down
                subprocess.run(cmd, capture_output=True)
            
            clips_created.append(clip_path)
    
    return clips_created


def split_all_videos(
    input_dir: Path,
    output_dir: Path,
    clip_duration: int = 10,
    max_size_mb: int = 100
):
    """Split all videos in a directory."""
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm'}
    videos = [f for f in input_dir.iterdir() 
              if f.is_file() and f.suffix.lower() in video_extensions]
    
    print(f"Found {len(videos)} videos to split")
    
    total_clips = 0
    
    for video in tqdm(videos, desc="Processing videos"):
        clips = split_video(video, output_dir, clip_duration, max_size_mb)
        total_clips += len(clips)
    
    print(f"\n✅ Created {total_clips} clips in: {output_dir}")
    return total_clips


def main():
    parser = argparse.ArgumentParser(description="Split videos into shorter clips")
    parser.add_argument("--input", "-i", default="data/videos",
                        help="Input directory with videos")
    parser.add_argument("--output", "-o", default="data/clips",
                        help="Output directory for clips")
    parser.add_argument("--duration", "-d", type=int, default=10,
                        help="Duration of each clip in seconds (default: 10)")
    parser.add_argument("--max-size", "-m", type=int, default=100,
                        help="Maximum size per clip in MB (default: 100)")
    
    args = parser.parse_args()
    
    # Check ffmpeg
    if not check_ffmpeg_installed():
        print("❌ FFmpeg is not installed!")
        print("Please install FFmpeg:")
        print("  Windows: winget install ffmpeg")
        print("  Or download from: https://ffmpeg.org/download.html")
        sys.exit(1)
    
    input_dir = Path(args.input)
    output_dir = Path(args.output)
    
    if not input_dir.exists():
        print(f"Error: Input directory not found: {input_dir}")
        sys.exit(1)
    
    split_all_videos(input_dir, output_dir, args.duration, args.max_size)


if __name__ == "__main__":
    main()
