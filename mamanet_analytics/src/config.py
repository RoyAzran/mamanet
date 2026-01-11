"""
Mamanet Analytics - Configuration Constants
"""

from enum import IntEnum
from typing import Dict


class MamanetAction(IntEnum):
    """Action classes for YOLO detection model"""
    BALL = 0
    CATCH = 1
    THROW = 2
    JUMP_THROW = 3
    STEP_THROW = 4
    BLOCK_ATTEMPT = 5
    FOUL_HIT = 6  # Hitting instead of catching


class GameState(IntEnum):
    """Game state classes for VideoMAE classification"""
    SERVICE = 0
    RALLY = 1
    DEAD_BALL = 2


# Action class names for display
ACTION_NAMES: Dict[int, str] = {
    0: "ball",
    1: "catch",
    2: "throw",
    3: "jump_throw",
    4: "step_throw",
    5: "block_attempt",
    6: "foul_hit",
}

# Game state names for display
GAME_STATE_NAMES: Dict[int, str] = {
    0: "service",
    1: "rally",
    2: "dead_ball",
}

# Colors for visualization (BGR format for OpenCV)
ACTION_COLORS: Dict[int, tuple] = {
    0: (0, 255, 255),    # Ball: Yellow
    1: (0, 255, 0),      # Catch: Green
    2: (255, 0, 0),      # Throw: Blue
    3: (255, 0, 255),    # Jump Throw: Magenta
    4: (0, 165, 255),    # Step Throw: Orange
    5: (128, 0, 128),    # Block Attempt: Purple
    6: (0, 0, 255),      # Foul Hit: Red
}

# ==========================================
# MAMANET GAME RULES
# ==========================================

# Dwell time (holding) rule
MAX_DWELL_TIME_SECONDS: float = 1.0

# Touch rules
MAX_TEAM_TOUCHES: int = 3
MAX_PASSES_BETWEEN_PLAYERS: int = 2

# Court dimensions
NET_HEIGHT_METERS: float = 2.24

# Scoring
POINTS_TO_WIN: int = 21
WIN_MARGIN: int = 2
BEST_OF_SETS: int = 3

# Step rules
MAX_STEPS_STANDARD: int = 0
MAX_STEPS_MOMENTUM: int = 1  # Exception A
MAX_STEPS_JUMP_THROW: int = 3  # Exception B (run-up)

# ==========================================
# MODEL CONFIGURATION
# ==========================================

# YOLO configuration
YOLO_CONF_THRESHOLD: float = 0.25
YOLO_IOU_THRESHOLD: float = 0.45
YOLO_IMG_SIZE: int = 640

# VideoMAE configuration
VIDEOMAE_NUM_FRAMES: int = 16
VIDEOMAE_FRAME_SAMPLE_RATE: int = 2
CLASSIFICATION_INTERVAL_FRAMES: int = 30

# Tracking configuration
BALL_TRAIL_FRAMES: int = 8
