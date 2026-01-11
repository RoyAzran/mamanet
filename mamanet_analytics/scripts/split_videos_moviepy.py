"""
Split long videos into shorter clips using MoviePy.

Usage:
    python split_videos_moviepy.py --input data/videos/ --output data/clips/ --duration 10
"""

import argparse
from pathlib import Path
from tqdm import tqdm


def split_video(video_path: Path, output_dir: Path, clip_duration: int = 10) -> list:
    """
    Split a video into clips using MoviePy.
    
    Args:
        video_path: Path to input video
        output_dir: Directory to save clips
        clip_duration: Duration of each clip in seconds
        
    Returns:
        List of created clip paths
    """
    try:
        from moviepy import VideoFileClip
    except ImportError:
        print("Installing moviepy...")
        import subprocess
        import sys
        subprocess.run([sys.executable, "-m", "pip", "install", "moviepy"], check=True)
        from moviepy import VideoFileClip
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    video_name = video_path.stem
    clips_created = []
    
    try:
        # Load video
        video = VideoFileClip(str(video_path))
        total_duration = video.duration
        
        print(f"  Processing: {video_path.name} ({total_duration:.1f}s)")
        
        # Calculate number of clips
        num_clips = int(total_duration // clip_duration) + 1
        
        for i in range(num_clips):
            start_time = i * clip_duration
            end_time = min(start_time + clip_duration, total_duration)
            
            # Skip very short clips
            if end_time - start_time < 2:
                continue
            
            # Output filename
            clip_name = f"{video_name}_clip_{i+1:03d}.mp4"
            clip_path = output_dir / clip_name
            
            # Extract clip
            clip = video.subclipped(start_time, end_time)
            
            # Write clip with reduced quality for smaller file size
            clip.write_videofile(
                str(clip_path),
                codec="libx264",
                audio_codec="aac",
                bitrate="2000k",  # Limit bitrate for smaller files
                preset="fast",
                logger=None  # Suppress verbose output
            )
            
            clip.close()
            clips_created.append(clip_path)
        
        video.close()
        
    except Exception as e:
        print(f"  Error processing {video_path.name}: {e}")
    
    return clips_created


def split_all_videos(input_dir: Path, output_dir: Path, clip_duration: int = 10):
    """Split all videos in a directory."""
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm'}
    videos = [f for f in input_dir.iterdir() 
              if f.is_file() and f.suffix.lower() in video_extensions]
    
    print(f"Found {len(videos)} videos to split")
    
    total_clips = 0
    
    for video in tqdm(videos, desc="Videos"):
        clips = split_video(video, output_dir, clip_duration)
        total_clips += len(clips)
        print(f"    Created {len(clips)} clips")
    
    print(f"\n✅ Created {total_clips} total clips in: {output_dir}")
    
    # Show file sizes
    clips = list(output_dir.glob("*.mp4"))
    if clips:
        sizes = [c.stat().st_size / (1024 * 1024) for c in clips]
        print(f"📊 Clip sizes: min={min(sizes):.1f}MB, max={max(sizes):.1f}MB, avg={sum(sizes)/len(sizes):.1f}MB")
    
    return total_clips


def main():
    parser = argparse.ArgumentParser(description="Split videos into shorter clips")
    parser.add_argument("--input", "-i", default="data/videos",
                        help="Input directory with videos")
    parser.add_argument("--output", "-o", default="data/clips",
                        help="Output directory for clips")
    parser.add_argument("--duration", "-d", type=int, default=10,
                        help="Duration of each clip in seconds (default: 10)")
    
    args = parser.parse_args()
    
    input_dir = Path(args.input)
    output_dir = Path(args.output)
    
    if not input_dir.exists():
        print(f"Error: Input directory not found: {input_dir}")
        return
    
    split_all_videos(input_dir, output_dir, args.duration)


if __name__ == "__main__":
    main()
