"""
Mamanet Analytics - Dwell Time Analyzer

Detects when a player holds the ball for more than 1 second.
"""

from typing import Optional, List
from dataclasses import dataclass

from ..config import MAX_DWELL_TIME_SECONDS
from ..data_structures import FoulEvent, FoulType, Detection


@dataclass
class HoldingState:
    """Tracks the current ball holding state"""
    player_id: Optional[int]
    catch_frame: int
    is_holding: bool = True


class DwellTimeAnalyzer:
    """
    Analyzer for detecting dwell time (holding) violations.
    
    In Mamanet, a player may hold the ball for a maximum of 1.0 second.
    If the ball velocity drops to 0 relative to the player's hands for >1s,
    it should be flagged as a "Delay Foul".
    
    Usage:
        analyzer = DwellTimeAnalyzer(fps=30)
        
        # When catch is detected
        analyzer.on_catch(frame_number=100, player_id=5)
        
        # Check for foul on each frame
        foul = analyzer.check_foul(current_frame=140)
        if foul:
            print(f"Foul detected: {foul.description}")
        
        # When throw is detected
        analyzer.on_throw(frame_number=125)
    """
    
    def __init__(self, fps: int = 30, max_dwell_seconds: float = MAX_DWELL_TIME_SECONDS):
        """
        Initialize the dwell time analyzer.
        
        Args:
            fps: Video frames per second
            max_dwell_seconds: Maximum allowed holding time in seconds
        """
        self.fps = fps
        self.max_dwell_seconds = max_dwell_seconds
        self.max_dwell_frames = int(fps * max_dwell_seconds)
        
        # Current holding state
        self.current_hold: Optional[HoldingState] = None
        
        # History of fouls detected
        self.fouls_detected: List[FoulEvent] = []
    
    def on_catch(self, frame_number: int, player_id: Optional[int] = None) -> None:
        """
        Called when a catch action is detected.
        
        Args:
            frame_number: Frame number where catch occurred
            player_id: Optional ID of the player who caught the ball
        """
        self.current_hold = HoldingState(
            player_id=player_id,
            catch_frame=frame_number,
            is_holding=True
        )
    
    def on_throw(self, frame_number: int) -> Optional[float]:
        """
        Called when a throw action is detected.
        
        Args:
            frame_number: Frame number where throw occurred
            
        Returns:
            Duration of hold in seconds, or None if no active hold
        """
        if self.current_hold is None:
            return None
        
        hold_duration = (frame_number - self.current_hold.catch_frame) / self.fps
        self.current_hold = None
        return hold_duration
    
    def check_foul(self, current_frame: int) -> Optional[FoulEvent]:
        """
        Check if the current hold exceeds the maximum allowed time.
        
        Args:
            current_frame: Current frame number
            
        Returns:
            FoulEvent if violation detected, None otherwise
        """
        if self.current_hold is None:
            return None
        
        frames_held = current_frame - self.current_hold.catch_frame
        
        if frames_held > self.max_dwell_frames:
            hold_duration = frames_held / self.fps
            
            foul = FoulEvent(
                foul_type=FoulType.DWELL_TIME,
                timestamp_ms=int(current_frame / self.fps * 1000),
                frame_number=current_frame,
                player_id=self.current_hold.player_id,
                description=f"Ball held for {hold_duration:.2f}s (max: {self.max_dwell_seconds}s)",
                confidence=1.0
            )
            
            # Add to history
            self.fouls_detected.append(foul)
            
            # Reset hold state to avoid repeated detections
            self.current_hold.is_holding = False
            
            return foul
        
        return None
    
    def get_current_hold_duration(self, current_frame: int) -> Optional[float]:
        """
        Get the current hold duration in seconds.
        
        Args:
            current_frame: Current frame number
            
        Returns:
            Duration in seconds, or None if not holding
        """
        if self.current_hold is None:
            return None
        
        frames_held = current_frame - self.current_hold.catch_frame
        return frames_held / self.fps
    
    def reset(self) -> None:
        """Reset the analyzer state."""
        self.current_hold = None
        self.fouls_detected.clear()
    
    def process_detection(self, detection: Detection, current_frame: int) -> Optional[FoulEvent]:
        """
        Process a detection and check for dwell time violations.
        
        Args:
            detection: Detection object with class_name
            current_frame: Current frame number
            
        Returns:
            FoulEvent if violation detected, None otherwise
        """
        if detection.class_name == "catch":
            self.on_catch(current_frame, detection.player_id)
        elif detection.class_name in ["throw", "jump_throw", "step_throw"]:
            self.on_throw(current_frame)
        
        return self.check_foul(current_frame)
