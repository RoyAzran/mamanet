"""
Mamanet Analytics - Source Package
"""

from .config import (
    MamanetAction,
    GameState,
    ACTION_NAMES,
    GAME_STATE_NAMES,
    MAX_DWELL_TIME_SECONDS,
    MAX_TEAM_TOUCHES,
)

from .data_structures import (
    BoundingBox,
    Detection,
    BallDetection,
    ThrowEvent,
    ThrowType,
    FoulEvent,
    FoulType,
    GameStateResult,
    RallyStats,
    MatchStats,
)

__all__ = [
    # Config
    "MamanetAction",
    "GameState",
    "ACTION_NAMES",
    "GAME_STATE_NAMES",
    "MAX_DWELL_TIME_SECONDS",
    "MAX_TEAM_TOUCHES",
    # Data structures
    "BoundingBox",
    "Detection",
    "BallDetection",
    "ThrowEvent",
    "ThrowType",
    "FoulEvent",
    "FoulType",
    "GameStateResult",
    "RallyStats",
    "MatchStats",
]
