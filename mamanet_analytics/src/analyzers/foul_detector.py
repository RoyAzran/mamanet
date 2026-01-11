"""
Mamanet Analytics - Foul Detector

Combines all foul detection logic into a unified interface.
"""

from typing import Optional, List
from dataclasses import dataclass

from ..data_structures import Detection, FoulEvent, FoulType
from .dwell_time_analyzer import DwellTimeAnalyzer
from .step_analyzer import StepAnalyzer
from .touch_counter import TouchCounter


class FoulDetector:
    """
    Unified foul detection combining all rule analyzers.
    
    Detects:
    - Dwell time violations (holding > 1 second)
    - Step violations
    - Touch violations
    - Hit violations (hitting instead of catching)
    
    Usage:
        detector = FoulDetector(fps=30)
        
        # Process detections frame by frame
        for frame_num, detections in enumerate(all_detections):
            fouls = detector.process_frame(frame_num, detections)
            for foul in fouls:
                print(f"Frame {frame_num}: {foul.description}")
        
        # Get summary
        summary = detector.get_summary()
    """
    
    def __init__(self, fps: int = 30):
        """
        Initialize the foul detector with all analyzers.
        
        Args:
            fps: Video frames per second
        """
        self.fps = fps
        
        # Initialize all analyzers
        self.dwell_analyzer = DwellTimeAnalyzer(fps=fps)
        self.step_analyzer = StepAnalyzer()
        self.touch_counter = TouchCounter()
        
        # All detected fouls
        self.all_fouls: List[FoulEvent] = []
    
    def process_frame(
        self, 
        frame_number: int, 
        detections: List[Detection],
        current_team: Optional[str] = None
    ) -> List[FoulEvent]:
        """
        Process all detections for a frame and check for fouls.
        
        Args:
            frame_number: Current frame number
            detections: List of detections for this frame
            current_team: Current team with possession (for touch counting)
            
        Returns:
            List of FoulEvents detected in this frame
        """
        frame_fouls: List[FoulEvent] = []
        
        for detection in detections:
            # Check for hit violation (hitting instead of catching)
            if detection.class_name == "foul_hit":
                foul = FoulEvent(
                    foul_type=FoulType.HIT,
                    timestamp_ms=int(frame_number / self.fps * 1000),
                    frame_number=frame_number,
                    player_id=detection.player_id,
                    description="Ball was hit instead of caught",
                    confidence=detection.confidence
                )
                frame_fouls.append(foul)
                self.all_fouls.append(foul)
            
            # Process catches for dwell time and touch counting
            elif detection.class_name == "catch":
                self.dwell_analyzer.on_catch(frame_number, detection.player_id)
                
                if current_team:
                    touch_foul = self.touch_counter.add_touch(
                        frame_number=frame_number,
                        player_id=detection.player_id,
                        team=current_team,
                        action="catch",
                        fps=self.fps
                    )
                    if touch_foul:
                        frame_fouls.append(touch_foul)
                        self.all_fouls.append(touch_foul)
            
            # Process throws
            elif detection.class_name in ["throw", "jump_throw", "step_throw"]:
                self.dwell_analyzer.on_throw(frame_number)
        
        # Check dwell time on every frame
        dwell_foul = self.dwell_analyzer.check_foul(frame_number)
        if dwell_foul:
            frame_fouls.append(dwell_foul)
            self.all_fouls.append(dwell_foul)
        
        return frame_fouls
    
    def analyze_throw(
        self,
        throw_type: str,
        steps_detected: int,
        ball_released_in_air: bool,
        throw_completed_before_landing: bool,
        frame_start: int,
        frame_end: int,
        player_id: Optional[int] = None
    ) -> Optional[FoulEvent]:
        """
        Analyze a throw action for step violations.
        
        Returns:
            FoulEvent if step violation detected, None otherwise
        """
        throw_event = self.step_analyzer.analyze_throw(
            throw_type=throw_type,
            steps_detected=steps_detected,
            ball_released_in_air=ball_released_in_air,
            throw_completed_before_landing=throw_completed_before_landing,
            frame_start=frame_start,
            frame_end=frame_end,
            player_id=player_id,
            fps=self.fps
        )
        
        if not throw_event.is_legal:
            foul = FoulEvent(
                foul_type=FoulType.STEPS,
                timestamp_ms=int(frame_end / self.fps * 1000),
                frame_number=frame_end,
                player_id=player_id,
                description=throw_event.violation_reason or "Step violation",
                confidence=0.9
            )
            self.all_fouls.append(foul)
            return foul
        
        return None
    
    def on_ball_cross_net(self) -> None:
        """Called when ball crosses the net."""
        self.touch_counter.on_ball_cross_net()
    
    def on_rally_end(self) -> None:
        """Called when a rally ends."""
        self.dwell_analyzer.reset()
        self.touch_counter.on_rally_end()
    
    def get_summary(self) -> dict:
        """
        Get a summary of all detected fouls.
        
        Returns:
            Dictionary with foul statistics
        """
        foul_counts = {}
        for foul_type in FoulType:
            count = len([f for f in self.all_fouls if f.foul_type == foul_type])
            if count > 0:
                foul_counts[foul_type.value] = count
        
        return {
            "total_fouls": len(self.all_fouls),
            "by_type": foul_counts,
            "throw_stats": self.step_analyzer.get_throw_statistics()
        }
    
    def get_fouls_in_range(self, start_frame: int, end_frame: int) -> List[FoulEvent]:
        """Get all fouls detected within a frame range."""
        return [f for f in self.all_fouls 
                if start_frame <= f.frame_number <= end_frame]
    
    def reset(self) -> None:
        """Reset all analyzers and clear foul history."""
        self.dwell_analyzer.reset()
        self.step_analyzer.reset()
        self.touch_counter.reset()
        self.all_fouls.clear()
