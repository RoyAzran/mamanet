"""
Extract frames from videos for annotation.

Usage:
    python extract_frames.py --video data/videos/game1.mp4
    python extract_frames.py --video data/videos/game1.mp4 --interval 30
    python extract_frames.py --video data/videos/game1.mp4 --output data/frames/game1
"""

import argparse
import cv2
from pathlib import Path
from tqdm import tqdm


def extract_frames(
    video_path: Path,
    output_dir: Path,
    frame_interval: int = 15,
    max_frames: int = None,
    start_time: float = 0,
    end_time: float = None
) -> int:
    """
    Extract frames from a video at regular intervals.
    
    Args:
        video_path: Path to the video file
        output_dir: Directory to save extracted frames
        frame_interval: Extract every N frames (default: 15, ~2 frames/sec at 30fps)
        max_frames: Maximum number of frames to extract
        start_time: Start time in seconds
        end_time: End time in seconds
        
    Returns:
        Number of frames extracted
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps
    
    print(f"Video: {video_path.name}")
    print(f"  Resolution: {int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))}x{int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))}")
    print(f"  FPS: {fps:.2f}")
    print(f"  Duration: {duration:.1f}s ({total_frames} frames)")
    print(f"  Extracting every {frame_interval} frames...")
    
    # Calculate frame range
    start_frame = int(start_time * fps) if start_time else 0
    end_frame = int(end_time * fps) if end_time else total_frames
    
    # Set start position
    if start_frame > 0:
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    
    extracted_count = 0
    frame_num = start_frame
    
    pbar = tqdm(total=(end_frame - start_frame) // frame_interval, desc="Extracting")
    
    while frame_num < end_frame:
        ret, frame = cap.read()
        if not ret:
            break
        
        if (frame_num - start_frame) % frame_interval == 0:
            # Save frame
            frame_filename = f"frame_{frame_num:06d}.jpg"
            frame_path = output_dir / frame_filename
            cv2.imwrite(str(frame_path), frame)
            
            extracted_count += 1
            pbar.update(1)
            
            if max_frames and extracted_count >= max_frames:
                break
        
        frame_num += 1
    
    pbar.close()
    cap.release()
    
    print(f"\n✅ Extracted {extracted_count} frames to: {output_dir}")
    return extracted_count


def extract_from_all_videos(
    videos_dir: Path,
    output_base_dir: Path,
    frame_interval: int = 15
):
    """Extract frames from all videos in a directory."""
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm'}
    videos = [f for f in videos_dir.iterdir() 
              if f.is_file() and f.suffix.lower() in video_extensions]
    
    print(f"Found {len(videos)} videos")
    
    for video in videos:
        output_dir = output_base_dir / video.stem
        print(f"\nProcessing: {video.name}")
        extract_frames(video, output_dir, frame_interval)


def main():
    parser = argparse.ArgumentParser(description="Extract frames from Mamanet videos")
    parser.add_argument("--video", "-v", required=True, 
                        help="Path to video file or directory with videos")
    parser.add_argument("--output", "-o", help="Output directory for frames")
    parser.add_argument("--interval", "-i", type=int, default=15,
                        help="Extract every N frames (default: 15)")
    parser.add_argument("--max", "-m", type=int, default=None,
                        help="Maximum frames to extract")
    parser.add_argument("--start", "-s", type=float, default=0,
                        help="Start time in seconds")
    parser.add_argument("--end", "-e", type=float, default=None,
                        help="End time in seconds")
    
    args = parser.parse_args()
    
    video_path = Path(args.video)
    script_dir = Path(__file__).parent.parent
    
    if video_path.is_dir():
        # Process all videos in directory
        output_dir = Path(args.output) if args.output else script_dir / "data/frames"
        extract_from_all_videos(video_path, output_dir, args.interval)
    else:
        # Single video
        if args.output:
            output_dir = Path(args.output)
        else:
            output_dir = script_dir / "data/frames" / video_path.stem
        
        extract_frames(
            video_path, 
            output_dir, 
            frame_interval=args.interval,
            max_frames=args.max,
            start_time=args.start,
            end_time=args.end
        )
    
    print("\n📝 Next steps:")
    print("  1. Upload frames to Roboflow: https://roboflow.com")
    print("  2. Create project with classes: ball, catch, throw, jump_throw, step_throw, block_attempt")
    print("  3. Annotate frames with bounding boxes")
    print("  4. Export in YOLO format")


if __name__ == "__main__":
    main()
