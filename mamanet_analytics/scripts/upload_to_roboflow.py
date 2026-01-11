"""
Upload frames to Roboflow for annotation.

Usage:
    python upload_to_roboflow.py --api-key YOUR_API_KEY --project PROJECT_NAME
    python upload_to_roboflow.py --api-key YOUR_API_KEY --project mamanet-actions --folder data/frames_sample
"""

import argparse
import os
from pathlib import Path
from tqdm import tqdm


def upload_to_roboflow(api_key: str, project_name: str, workspace: str, folder: Path, batch_size: int = 50):
    """
    Upload images to Roboflow project.
    
    Args:
        api_key: Roboflow API key
        project_name: Name of the Roboflow project (e.g., "mamanet-actions")
        workspace: Roboflow workspace name
        folder: Folder containing images to upload
        batch_size: Number of images to upload at a time
    """
    try:
        from roboflow import Roboflow
    except ImportError:
        print("Installing roboflow...")
        import subprocess
        import sys
        subprocess.run([sys.executable, "-m", "pip", "install", "roboflow"], check=True)
        from roboflow import Roboflow
    
    # Initialize Roboflow
    print(f"Connecting to Roboflow...")
    rf = Roboflow(api_key=api_key)
    
    # Get project
    print(f"Accessing project: {workspace}/{project_name}")
    project = rf.workspace(workspace).project(project_name)
    
    # Get all images
    image_extensions = {'.jpg', '.jpeg', '.png', '.webp'}
    images = [f for f in folder.iterdir() 
              if f.is_file() and f.suffix.lower() in image_extensions]
    
    print(f"Found {len(images)} images to upload")
    
    # Upload images
    success_count = 0
    error_count = 0
    
    for image_path in tqdm(images, desc="Uploading"):
        try:
            project.upload(str(image_path))
            success_count += 1
        except Exception as e:
            error_count += 1
            if error_count <= 5:  # Only show first 5 errors
                print(f"\nError uploading {image_path.name}: {e}")
    
    print(f"\n✅ Upload complete!")
    print(f"   Successfully uploaded: {success_count}")
    print(f"   Errors: {error_count}")
    print(f"\n📝 Next step: Go to Roboflow and start annotating!")
    print(f"   https://app.roboflow.com/{workspace}/{project_name}/annotate")


def main():
    parser = argparse.ArgumentParser(description="Upload frames to Roboflow")
    parser.add_argument("--api-key", "-k", required=True,
                        help="Your Roboflow API key")
    parser.add_argument("--workspace", "-w", required=True,
                        help="Your Roboflow workspace name")
    parser.add_argument("--project", "-p", required=True,
                        help="Roboflow project name (e.g., mamanet-actions)")
    parser.add_argument("--folder", "-f", default="data/frames_sample",
                        help="Folder containing images to upload")
    
    args = parser.parse_args()
    
    folder = Path(args.folder)
    if not folder.exists():
        print(f"Error: Folder not found: {folder}")
        return
    
    upload_to_roboflow(
        api_key=args.api_key,
        project_name=args.project,
        workspace=args.workspace,
        folder=folder
    )


if __name__ == "__main__":
    main()
