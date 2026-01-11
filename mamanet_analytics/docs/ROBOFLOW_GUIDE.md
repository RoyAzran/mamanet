# Roboflow Step-by-Step Guide for Mamanet

## 🎯 Overview

Roboflow is a free tool for annotating images for machine learning. We'll use it to label Mamanet game frames with bounding boxes around actions like catches, throws, etc.

---

## Step 1: Create Account (2 minutes)

1. Go to **[roboflow.com](https://roboflow.com)**
2. Click **"Sign Up Free"** (top right)
3. Sign up with Google (easiest) or email
4. Choose **"Starter"** plan (FREE - 10,000 images)
5. Skip any onboarding tutorials

---

## Step 2: Create New Project (1 minute)

1. Click **"Create New Project"** button
2. Fill in:
   - **Project Name**: `Mamanet Actions`
   - **Project Type**: Select **"Object Detection"**
   - **What are you detecting?**: `Sports actions in Mamanet games`
3. Click **"Create Project"**

---

## Step 3: Upload Images (5 minutes)

### First, extract frames from your videos:

Open terminal and run:
```powershell
cd e:\python\volleyball_analytics\mamanet_analytics
python scripts/extract_frames.py --video data/videos/ --interval 30
```

This creates frames in `data/frames/` folder.

### Then upload to Roboflow:

1. In Roboflow, click **"Upload"** tab
2. Drag and drop the `data/frames/` folder
3. Or click **"Select Files"** and choose images
4. Wait for upload to complete
5. Click **"Save and Continue"**

---

## Step 4: Add Classes (2 minutes)

1. Go to **"Annotate"** tab
2. Click **"Classes"** panel (left side)
3. Add each class by typing and pressing Enter:

| Class Name | Color (auto-assigned) |
|------------|----------------------|
| `ball` | 🟡 |
| `catch` | 🟢 |
| `throw` | 🔵 |
| `jump_throw` | 🟣 |
| `step_throw` | 🟠 |
| `block_attempt` | 🔴 |
| `foul_hit` | ⚫ |

---

## Step 5: Annotate Images (Main Work)

### How to draw bounding boxes:

1. Click on an image to open the annotation editor
2. Click the **Bounding Box** tool (or press `B`)
3. Select a class from the right panel
4. Click and drag to draw a box around the object
5. Adjust corners if needed
6. Press `D` to go to next image
7. Press `A` to go back

### Keyboard shortcuts:
| Key | Action |
|-----|--------|
| `B` | Bounding box tool |
| `D` | Next image |
| `A` | Previous image |
| `1-7` | Select class 1-7 |
| `Delete` | Delete selected box |
| `Ctrl+S` | Save |

### What to annotate:

#### 🏐 Ball
- Draw a TIGHT box around the ball only
- Annotate in EVERY frame where ball is visible
- Even if blurry

#### ✋ Catch
- Draw box around the player's upper body + arms + ball
- Start from head to waist
- Include the ball

#### 💪 Throw
- Box around player during throwing motion
- From wind-up to release
- Include throwing arm

#### 🦘 Jump Throw
- Player is in the air
- Full body box during jump
- Ball being released mid-air

#### 👟 Step Throw  
- Player takes 1 step while throwing
- Box around player during step motion

#### 🙌 Block Attempt
- Player at net with arms raised
- Upper body + raised arms

#### ❌ Foul Hit
- Player striking/hitting the ball (not catching)
- Box around hitting player

---

## Step 6: Generate Dataset (2 minutes)

After annotating at least 100-200 images:

1. Go to **"Generate"** tab (or "Versions")
2. Click **"Create New Version"**
3. Preprocessing options:
   - ✅ Auto-Orient
   - ✅ Resize: `640x640`
4. Augmentation (recommended for small datasets):
   - ✅ Flip: Horizontal
   - ✅ Brightness: -15% to +15%
   - ✅ Blur: Up to 1px
5. Click **"Generate"**

---

## Step 7: Export Dataset (1 minute)

1. After generation completes, click **"Export"**
2. Select format: **"YOLOv8"**
3. Click **"Continue"**
4. Choose **"Download zip to computer"**
5. Download and extract to:
   ```
   e:\python\volleyball_analytics\mamanet_analytics\data\annotations\
   ```

The structure should look like:
```
data/annotations/
├── data.yaml
├── train/
│   ├── images/
│   └── labels/
├── valid/
│   ├── images/
│   └── labels/
└── test/
    ├── images/
    └── labels/
```

---

## Step 8: Train Your Model

Once you have the exported dataset:

```powershell
cd e:\python\volleyball_analytics\mamanet_analytics
python scripts/train_action_model.py --data data/annotations/data.yaml --epochs 100
```

---

## 💡 Tips for Good Annotations

### Quality over Quantity
- 100 well-annotated images > 500 poorly annotated

### Be Consistent
- Same size boxes for same actions
- Same positioning (head to waist for catches)

### Annotate Everything Visible
- If you see a ball, annotate it
- If a player is catching, annotate "catch"
- Don't skip objects because they're small/blurry

### Minimum Annotations for POC
| Class | Minimum |
|-------|---------|
| ball | 300 |
| catch | 200 |
| throw | 200 |
| jump_throw | 100 |
| step_throw | 50 |
| block_attempt | 50 |
| foul_hit | 30 |

**Total: ~1000 annotations across ~300 images**

---

## 🆘 Troubleshooting

### "Upload failed"
- Try smaller batches (100 images at a time)
- Check image format (JPG/PNG)

### "Not enough images"
- Extract more frames with smaller interval:
  ```
  python scripts/extract_frames.py --video data/videos/ --interval 15
  ```

### "Model not training well"
- Add more annotations
- Check annotation quality
- Try more augmentations

---

## 📞 Need Help?

Roboflow has great documentation: [docs.roboflow.com](https://docs.roboflow.com)

Or message me here and I'll help! 🙂
