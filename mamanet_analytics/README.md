# Mamanet Analytics POC

A computer vision system for analyzing Mamanet (Catchball) games.

## Quick Start

### 1. Download Videos from YouTube

```bash
# Install yt-dlp
pip install yt-dlp

# Download a video
python scripts/download_video.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

### 2. Extract Frames for Annotation

```bash
python scripts/extract_frames.py --video data/videos/game1.mp4 --output data/frames/game1
```

### 3. Annotate with Roboflow (Recommended for POC)

1. Create free account at https://roboflow.com
2. Create new project with classes: ball, catch, throw, jump_throw, step_throw, block_attempt
3. Upload frames from `data/frames/`
4. Annotate and export in YOLO format

### 4. Train Model

```bash
python scripts/train_action_model.py --data data/annotations --epochs 100
```

## Project Structure

```
mamanet_analytics/
├── src/                 # Source code
├── data/
│   ├── videos/          # Downloaded game videos
│   ├── frames/          # Extracted frames for annotation
│   ├── annotations/     # YOLO format labels
│   └── clips/           # Video clips for game state training
├── weights/             # Trained model weights
├── scripts/             # Utility scripts
└── notebooks/           # Jupyter notebooks
```

## Mamanet Rules Implemented

- **Dwell Time**: Max 1 second holding
- **Steps**: 0 steps (with exceptions for momentum/jump throws)
- **Touches**: Max 3 per team, max 2 passes
- **Libero**: Special rules for serving and attacks
