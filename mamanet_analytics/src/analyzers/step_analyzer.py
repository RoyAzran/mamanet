"""
Mamanet Analytics - Step Analyzer

Analyzes player movement during throws to detect step violations.
"""

from typing import Optional, List
from dataclasses import dataclass

from ..config import MAX_STEPS_STANDARD, MAX_STEPS_MOMENTUM, MAX_STEPS_JUMP_THROW
from ..data_structures import ThrowEvent, ThrowType, FoulEvent, FoulType


class StepAnalyzer:
    """
    Analyzes player movement during throws to detect step violations.
    
    Mamanet Step Rules:
    - Standard: Zero steps allowed with the ball. Must throw from the point of catch.
    - Exception A (Momentum): 1 step is allowed if throw is completed before foot lands.
    - Exception B (Jump Throw): Up to 2-3 steps ending in a jump are allowed,
      provided the ball is released while in the air (before landing).
    
    Usage:
        analyzer = StepAnalyzer()
        
        # Analyze a throw
        result = analyzer.analyze_throw(
            throw_type="jump_throw",
            steps_detected=2,
            ball_released_in_air=True,
            throw_completed_before_landing=True,
            frame_start=100,
            frame_end=130
        )
        
        if not result.is_legal:
            print(f"Violation: {result.violation_reason}")
    """
    
    def __init__(self):
        """Initialize the step analyzer."""
        self.throw_history: List[ThrowEvent] = []
        self.fouls_detected: List[FoulEvent] = []
    
    def analyze_throw(
        self,
        throw_type: str,
        steps_detected: int,
        ball_released_in_air: bool,
        throw_completed_before_landing: bool,
        frame_start: int,
        frame_end: int,
        player_id: Optional[int] = None,
        fps: int = 30
    ) -> ThrowEvent:
        """
        Analyze a throw for step violations.
        
        Args:
            throw_type: Type of throw ("standard", "step_throw", "jump_throw")
            steps_detected: Number of steps detected during the throw
            ball_released_in_air: Whether ball was released while player was in air
            throw_completed_before_landing: Whether throw completed before foot landed
            frame_start: Starting frame of the throw action
            frame_end: Ending frame of the throw action
            player_id: Optional player ID
            fps: Video frames per second
            
        Returns:
            ThrowEvent with analysis results
        """
        is_legal = False
        violation_reason = None
        
        # Convert string to enum
        try:
            throw_type_enum = ThrowType(throw_type)
        except ValueError:
            throw_type_enum = ThrowType.STANDARD
        
        # Apply rules based on throw type
        if throw_type_enum == ThrowType.STANDARD:
            # Standard throw: 0 steps allowed
            if steps_detected == 0:
                is_legal = True
            else:
                violation_reason = f"Standard throw with {steps_detected} steps (0 allowed)"
                
        elif throw_type_enum == ThrowType.STEP_THROW:
            # Exception A: 1 step if throw completes before foot lands
            if steps_detected <= MAX_STEPS_MOMENTUM:
                if throw_completed_before_landing:
                    is_legal = True
                else:
                    violation_reason = "Step throw: Ball not released before foot landed"
            else:
                violation_reason = f"Step throw with {steps_detected} steps (max {MAX_STEPS_MOMENTUM})"
                
        elif throw_type_enum == ThrowType.JUMP_THROW:
            # Exception B: 2-3 steps ending in jump, ball released in air
            if steps_detected <= MAX_STEPS_JUMP_THROW:
                if ball_released_in_air:
                    is_legal = True
                else:
                    violation_reason = "Jump throw: Ball not released before landing"
            else:
                violation_reason = f"Jump throw with {steps_detected} steps (max {MAX_STEPS_JUMP_THROW})"
        
        # Create throw event
        throw_event = ThrowEvent(
            throw_type=throw_type_enum,
            steps_count=steps_detected,
            ball_released_in_air=ball_released_in_air,
            is_legal=is_legal,
            frame_start=frame_start,
            frame_end=frame_end,
            player_id=player_id,
            violation_reason=violation_reason
        )
        
        # Add to history
        self.throw_history.append(throw_event)
        
        # Create foul event if violation detected
        if not is_legal and violation_reason:
            foul = FoulEvent(
                foul_type=FoulType.STEPS,
                timestamp_ms=int(frame_end / fps * 1000),
                frame_number=frame_end,
                player_id=player_id,
                description=violation_reason,
                confidence=0.9  # Step detection may have some uncertainty
            )
            self.fouls_detected.append(foul)
        
        return throw_event
    
    def get_throw_statistics(self) -> dict:
        """
        Get statistics about throws analyzed.
        
        Returns:
            Dictionary with throw statistics
        """
        if not self.throw_history:
            return {
                "total_throws": 0,
                "legal_throws": 0,
                "illegal_throws": 0,
                "by_type": {}
            }
        
        legal_count = sum(1 for t in self.throw_history if t.is_legal)
        
        by_type = {}
        for throw in self.throw_history:
            type_name = throw.throw_type.value
            if type_name not in by_type:
                by_type[type_name] = {"total": 0, "legal": 0}
            by_type[type_name]["total"] += 1
            if throw.is_legal:
                by_type[type_name]["legal"] += 1
        
        return {
            "total_throws": len(self.throw_history),
            "legal_throws": legal_count,
            "illegal_throws": len(self.throw_history) - legal_count,
            "by_type": by_type
        }
    
    def reset(self) -> None:
        """Reset the analyzer state."""
        self.throw_history.clear()
        self.fouls_detected.clear()
