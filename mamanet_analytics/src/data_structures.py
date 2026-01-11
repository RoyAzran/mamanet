"""
Mamanet Analytics - Data Structures
"""

from dataclasses import dataclass, field
from typing import Optional, List
from enum import Enum


@dataclass
class BoundingBox:
    """Bounding box coordinates"""
    x1: float
    y1: float
    x2: float
    y2: float
    
    @property
    def center(self) -> tuple:
        """Get center point of bounding box"""
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)
    
    @property
    def width(self) -> float:
        return self.x2 - self.x1
    
    @property
    def height(self) -> float:
        return self.y2 - self.y1
    
    @property
    def area(self) -> float:
        return self.width * self.height


@dataclass
class Detection:
    """Single detection from the action model"""
    class_id: int
    class_name: str
    confidence: float
    bbox: BoundingBox
    frame_number: int
    player_id: Optional[int] = None
    

@dataclass
class BallDetection:
    """Ball detection with tracking info"""
    bbox: BoundingBox
    confidence: float
    frame_number: int
    track_id: Optional[int] = None
    velocity: Optional[tuple] = None  # (vx, vy) pixels per frame


class ThrowType(Enum):
    """Types of throws in Mamanet"""
    STANDARD = "standard"
    STEP_THROW = "step_throw"
    JUMP_THROW = "jump_throw"


@dataclass
class ThrowEvent:
    """Analysis of a throw action"""
    throw_type: ThrowType
    steps_count: int
    ball_released_in_air: bool
    is_legal: bool
    frame_start: int
    frame_end: int
    player_id: Optional[int] = None
    violation_reason: Optional[str] = None


class FoulType(Enum):
    """Types of fouls in Mamanet"""
    DWELL_TIME = "dwell_time"      # Holding ball > 1 second
    STEPS = "steps"                 # Too many steps
    HIT = "hit"                     # Hitting instead of catching
    TOUCHES = "touches"             # Too many team touches
    DOUBLE_TOUCH = "double_touch"   # Same player touches twice
    LIBERO_ATTACK = "libero_attack" # Libero attacking above net


@dataclass
class FoulEvent:
    """Detected rule violation"""
    foul_type: FoulType
    timestamp_ms: int
    frame_number: int
    description: str
    player_id: Optional[int] = None
    confidence: float = 1.0


@dataclass
class GameStateResult:
    """Result from game state classification"""
    predicted_class: str
    confidence: float
    frame_start: int
    frame_end: int
    all_probabilities: Optional[dict] = None


@dataclass
class RallyStats:
    """Statistics for a single rally"""
    rally_id: int
    start_frame: int
    end_frame: int
    duration_seconds: float
    touches_team_a: int
    touches_team_b: int
    winner: Optional[str] = None  # "team_a", "team_b", or None if ongoing
    fouls: List[FoulEvent] = field(default_factory=list)


@dataclass
class MatchStats:
    """Overall match statistics"""
    total_rallies: int
    total_fouls: int
    foul_breakdown: dict  # FoulType -> count
    avg_rally_duration: float
    score_team_a: int
    score_team_b: int
    current_set: int
