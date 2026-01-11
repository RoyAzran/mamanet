# Mamanet Annotation Guidelines

## Overview

This guide explains how to annotate Mamanet (Catchball) game videos for training machine learning models.

## Classes to Annotate

| Class ID | Class Name | Description | How to Annotate |
|----------|------------|-------------|-----------------|
| 0 | `ball` | The game ball | Tight box around the ball |
| 1 | `catch` | Player catching the ball | Box around player + ball during catch |
| 2 | `throw` | Standard throw (no steps) | Box around player during throw motion |
| 3 | `jump_throw` | Jump throw ending in air | Box around player during jump throw |
| 4 | `step_throw` | Throw with 1 momentum step | Box around player during step throw |
| 5 | `block_attempt` | Player attempting to block | Box around blocking player |
| 6 | `foul_hit` | Hitting ball instead of catch | Box around player hitting (not catching) |

## Annotation Examples

### Ball
- Draw a tight bounding box exactly around the ball
- Annotate in EVERY frame where ball is visible
- Even if blurry, annotate if identifiable

```
Good:  [tight box around ball only]
Bad:   [large box including nearby players]
```

### Catch
- Draw box from player's head to waist, including extended arms
- Include the ball in the box
- Annotate only during the catch action (hands receiving ball)

```
Timing: Start when hands reach for ball → End when ball is secured
```

### Throw (Standard)
- Player is stationary (no steps taken)
- Box includes throwing arm motion
- Annotate from wind-up to release

### Jump Throw
- Player takes steps and jumps
- Ball is released while in the air
- Box should include the full jumping player

### Step Throw
- Player takes 1 step during throw
- Ball released before landing foot
- Less common, watch for momentum throws

### Block Attempt
- Player at the net with arms raised
- Annotating the blocking motion
- Include full upper body

### Foul - Hit
- Player strikes ball instead of catching
- Similar to volleyball hit
- Important for foul detection

## Annotation Tips

### Frame Selection
1. **Key frames**: Focus on frames where action is clearest
2. **Action start/mid/end**: Annotate at least 3 frames per action
3. **Ball always**: Annotate ball in every frame it appears

### Bounding Box Quality
- Tight but complete (include all relevant body parts)
- Consistent sizing across frames
- Don't cut off hands or ball

### Difficult Cases
- **Partial occlusion**: Still annotate if >50% visible
- **Multiple simultaneous actions**: Annotate all of them
- **Unclear action**: Skip or mark for review

## Roboflow Workflow

### 1. Create Project
- Go to [roboflow.com](https://roboflow.com)
- Create new project: "Mamanet Actions"
- Type: Object Detection
- Classes: ball, catch, throw, jump_throw, step_throw, block_attempt, foul_hit

### 2. Upload Images
- Upload extracted frames from `data/frames/`
- Start with 100-200 frames per video

### 3. Annotate
- Use bounding box tool
- Select class, draw box
- Use keyboard shortcuts for speed:
  - `1-7`: Select class
  - `D`: Next image
  - `A`: Previous image

### 4. Review & Export
- Review all annotations
- Generate dataset version
- Export in "YOLO v8" format
- Download and place in `data/annotations/`

## Dataset Structure (YOLO format)

After export, structure should be:
```
data/annotations/
├── data.yaml
├── train/
│   ├── images/
│   │   ├── frame_000001.jpg
│   │   └── ...
│   └── labels/
│       ├── frame_000001.txt
│       └── ...
├── val/
│   ├── images/
│   └── labels/
└── test/
    ├── images/
    └── labels/
```

## Label File Format (YOLO)

Each `.txt` file contains one line per object:
```
<class_id> <x_center> <y_center> <width> <height>
```

All values are normalized (0-1 relative to image size).

Example `frame_000100.txt`:
```
0 0.45 0.32 0.03 0.03
1 0.52 0.65 0.15 0.35
```

## Minimum Annotations for POC

| Class | Minimum | Recommended |
|-------|---------|-------------|
| ball | 500 | 1500 |
| catch | 300 | 1000 |
| throw | 300 | 1000 |
| jump_throw | 150 | 500 |
| step_throw | 100 | 300 |
| block_attempt | 100 | 300 |
| foul_hit | 50 | 200 |

**Total minimum: ~1500 annotations across ~500 images**

---

## 5. Jersey Numbers (For Statistics)

To track player statistics, we need to identify the number on their shirt.

### What to Label
- **Class Name**: `jersey_X` (where X is the number, e.g., `jersey_5`, `jersey_12`)
- **Bounding Box**: Draw a **TIGHT** box around the **number itself** on the shirt.
- **Do NOT** draw the box around the entire player for this class.

### Examples
- If you see player #5:
  1. Draw box around the number "5" on her back/chest.
  2. Label it `jersey_5`.
- If you see player #12:
  1. Draw box around "12".
  2. Label it `jersey_12`.

### Tips
- Only label legible numbers. If it's too blurry to read, skip it.
- It's okay if a player has both a `catch` box (around her body) and a `jersey_5` box (around the number).
