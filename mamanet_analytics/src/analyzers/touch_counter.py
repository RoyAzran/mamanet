"""
Mamanet Analytics - Touch Counter

Counts team touches and detects violations.
"""

from typing import Optional, List
from dataclasses import dataclass, field

from ..config import MAX_TEAM_TOUCHES, MAX_PASSES_BETWEEN_PLAYERS
from ..data_structures import FoulEvent, FoulType


@dataclass
class TouchInfo:
    """Information about a single touch"""
    frame_number: int
    player_id: Optional[int]
    team: str  # "team_a" or "team_b"
    action: str  # "catch", "throw", etc.


class TouchCounter:
    """
    Counts touches per team and detects violations.
    
    Mamanet Touch Rules:
    - Maximum 3 touches per team to return the ball
    - Maximum 2 passes between teammates (meaning 3 players can touch)
    
    Usage:
        counter = TouchCounter()
        
        # Register touches
        counter.add_touch(frame=100, player_id=1, team="team_a", action="catch")
        counter.add_touch(frame=110, player_id=2, team="team_a", action="throw")
        
        # Check status
        print(f"Team A touches: {counter.get_touch_count('team_a')}")
        
        # Ball crosses net - reset
        counter.on_ball_cross_net()
    """
    
    def __init__(self, max_touches: int = MAX_TEAM_TOUCHES, 
                 max_passes: int = MAX_PASSES_BETWEEN_PLAYERS):
        """
        Initialize the touch counter.
        
        Args:
            max_touches: Maximum touches allowed per team
            max_passes: Maximum passes between teammates
        """
        self.max_touches = max_touches
        self.max_passes = max_passes
        
        # Current rally touches
        self.current_rally_touches: List[TouchInfo] = []
        
        # Which team currently has the ball
        self.current_team: Optional[str] = None
        
        # Touch count for current possession
        self.current_possession_count: int = 0
        
        # Fouls detected
        self.fouls_detected: List[FoulEvent] = []
    
    def add_touch(
        self, 
        frame_number: int, 
        player_id: Optional[int], 
        team: str, 
        action: str,
        fps: int = 30
    ) -> Optional[FoulEvent]:
        """
        Register a touch and check for violations.
        
        Args:
            frame_number: Frame where touch occurred
            player_id: ID of the player
            team: Team identifier ("team_a" or "team_b")
            action: Action type (e.g., "catch", "throw")
            fps: Video frames per second
            
        Returns:
            FoulEvent if violation detected, None otherwise
        """
        touch = TouchInfo(
            frame_number=frame_number,
            player_id=player_id,
            team=team,
            action=action
        )
        
        self.current_rally_touches.append(touch)
        
        # Check if team changed (ball crossed net)
        if self.current_team != team:
            self.current_team = team
            self.current_possession_count = 0
        
        # Only count catches as touches (not throws)
        if action == "catch":
            self.current_possession_count += 1
            
            # Check for too many touches
            if self.current_possession_count > self.max_touches:
                foul = FoulEvent(
                    foul_type=FoulType.TOUCHES,
                    timestamp_ms=int(frame_number / fps * 1000),
                    frame_number=frame_number,
                    player_id=player_id,
                    description=f"Team {team} exceeded {self.max_touches} touches ({self.current_possession_count})",
                    confidence=1.0
                )
                self.fouls_detected.append(foul)
                return foul
            
            # Check for double touch (same player twice in a row)
            if len(self.current_rally_touches) >= 2:
                prev_touch = self._get_previous_catch(team)
                if prev_touch and prev_touch.player_id == player_id:
                    foul = FoulEvent(
                        foul_type=FoulType.DOUBLE_TOUCH,
                        timestamp_ms=int(frame_number / fps * 1000),
                        frame_number=frame_number,
                        player_id=player_id,
                        description=f"Player {player_id} touched ball twice consecutively",
                        confidence=1.0
                    )
                    self.fouls_detected.append(foul)
                    return foul
        
        return None
    
    def _get_previous_catch(self, team: str) -> Optional[TouchInfo]:
        """Get the previous catch by the same team."""
        catches = [t for t in self.current_rally_touches[:-1] 
                   if t.team == team and t.action == "catch"]
        return catches[-1] if catches else None
    
    def on_ball_cross_net(self) -> None:
        """Called when ball crosses the net. Resets possession count."""
        self.current_possession_count = 0
        # Team will be updated on next touch
    
    def on_rally_end(self) -> None:
        """Called when rally ends. Resets all counts."""
        self.current_rally_touches.clear()
        self.current_team = None
        self.current_possession_count = 0
    
    def get_touch_count(self, team: str) -> int:
        """Get current touch count for a team."""
        if self.current_team == team:
            return self.current_possession_count
        return 0
    
    def get_rally_statistics(self) -> dict:
        """Get statistics for the current rally."""
        team_a_touches = len([t for t in self.current_rally_touches 
                              if t.team == "team_a" and t.action == "catch"])
        team_b_touches = len([t for t in self.current_rally_touches 
                              if t.team == "team_b" and t.action == "catch"])
        
        return {
            "team_a_touches": team_a_touches,
            "team_b_touches": team_b_touches,
            "total_touches": len(self.current_rally_touches),
            "current_possession": self.current_team,
            "current_possession_count": self.current_possession_count
        }
    
    def reset(self) -> None:
        """Reset all state."""
        self.current_rally_touches.clear()
        self.current_team = None
        self.current_possession_count = 0
        self.fouls_detected.clear()
