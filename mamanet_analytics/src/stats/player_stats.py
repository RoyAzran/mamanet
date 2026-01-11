"""
Mamanet Analytics - Player Statistics Tracker

Tracks per-player statistics by jersey number and generates reports.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from collections import defaultdict
import json
from pathlib import Path


@dataclass
class PlayerStats:
    """Statistics for a single player"""
    jersey_number: int
    name: str = ""
    team: str = ""
    
    # Action counts
    catches: int = 0
    throws: int = 0
    jump_throws: int = 0
    step_throws: int = 0
    blocks: int = 0
    points: int = 0
    
    # Attempts (for calculating percentages)
    catch_attempts: int = 0
    throw_attempts: int = 0
    block_attempts: int = 0
    
    # Fouls
    fouls: int = 0
    dwell_time_fouls: int = 0
    step_fouls: int = 0
    
    @property
    def catch_success_rate(self) -> float:
        """Catch success percentage"""
        if self.catch_attempts == 0:
            return 0.0
        return (self.catches / self.catch_attempts) * 100
    
    @property
    def throw_success_rate(self) -> float:
        """Throw success percentage"""
        if self.throw_attempts == 0:
            return 0.0
        return (self.throws / self.throw_attempts) * 100
    
    @property
    def block_success_rate(self) -> float:
        """Block success percentage"""
        if self.block_attempts == 0:
            return 0.0
        return (self.blocks / self.block_attempts) * 100
    
    @property
    def total_actions(self) -> int:
        """Total number of actions"""
        return self.catches + self.throws + self.jump_throws + self.step_throws + self.blocks
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "jersey": self.jersey_number,
            "name": self.name,
            "team": self.team,
            "catches": self.catches,
            "catch_attempts": self.catch_attempts,
            "catch_rate": round(self.catch_success_rate, 1),
            "throws": self.throws,
            "throw_attempts": self.throw_attempts,
            "throw_rate": round(self.throw_success_rate, 1),
            "jump_throws": self.jump_throws,
            "step_throws": self.step_throws,
            "blocks": self.blocks,
            "block_attempts": self.block_attempts,
            "block_rate": round(self.block_success_rate, 1),
            "points": self.points,
            "fouls": self.fouls,
            "total_actions": self.total_actions
        }


@dataclass
class TeamStats:
    """Statistics for a team"""
    name: str
    players: Dict[int, PlayerStats] = field(default_factory=dict)
    
    @property
    def total_catches(self) -> int:
        return sum(p.catches for p in self.players.values())
    
    @property
    def total_throws(self) -> int:
        return sum(p.throws for p in self.players.values())
    
    @property
    def total_blocks(self) -> int:
        return sum(p.blocks for p in self.players.values())
    
    @property
    def total_points(self) -> int:
        return sum(p.points for p in self.players.values())
    
    @property
    def total_fouls(self) -> int:
        return sum(p.fouls for p in self.players.values())
    
    @property
    def total_actions(self) -> int:
        return sum(p.total_actions for p in self.players.values())
    
    def get_player_percentage(self, jersey: int, stat: str) -> float:
        """Get player's percentage of team total for a stat"""
        if jersey not in self.players:
            return 0.0
        
        player = self.players[jersey]
        team_total = getattr(self, f"total_{stat}s", 0)
        
        if team_total == 0:
            return 0.0
        
        player_stat = getattr(player, f"{stat}s", 0)
        return (player_stat / team_total) * 100
    
    def to_dict(self) -> dict:
        return {
            "team": self.name,
            "totals": {
                "catches": self.total_catches,
                "throws": self.total_throws,
                "blocks": self.total_blocks,
                "points": self.total_points,
                "fouls": self.total_fouls,
                "total_actions": self.total_actions
            },
            "players": [p.to_dict() for p in sorted(
                self.players.values(), 
                key=lambda x: x.points, 
                reverse=True
            )]
        }


class GameStatsTracker:
    """
    Tracks statistics for a single game.
    
    Usage:
        tracker = GameStatsTracker("game_01")
        tracker.load_roster("data/rosters/game_01.json")
        
        # When AI detects action
        tracker.record_action(
            jersey=5,
            action="catch",
            success=True,
            frame=1234
        )
        
        # Get report
        report = tracker.generate_report()
    """
    
    def __init__(self, game_id: str):
        self.game_id = game_id
        self.team_a = TeamStats(name="Team A")
        self.team_b = TeamStats(name="Team B")
        self.action_log: List[dict] = []
    
    def load_roster(self, roster_path: str) -> None:
        """
        Load team rosters from JSON file.
        
        Expected format:
        {
            "team_a": {
                "name": "הכחולות",
                "players": {
                    "1": "שרה כהן",
                    "5": "מיכל לוי"
                }
            },
            "team_b": {
                "name": "האדומות",
                "players": {
                    "3": "רונית אברהם"
                }
            }
        }
        """
        with open(roster_path, 'r', encoding='utf-8') as f:
            roster = json.load(f)
        
        self.team_a.name = roster.get("team_a", {}).get("name", "Team A")
        self.team_b.name = roster.get("team_b", {}).get("name", "Team B")
        
        for jersey_str, name in roster.get("team_a", {}).get("players", {}).items():
            jersey = int(jersey_str)
            self.team_a.players[jersey] = PlayerStats(
                jersey_number=jersey,
                name=name,
                team=self.team_a.name
            )
        
        for jersey_str, name in roster.get("team_b", {}).get("players", {}).items():
            jersey = int(jersey_str)
            self.team_b.players[jersey] = PlayerStats(
                jersey_number=jersey,
                name=name,
                team=self.team_b.name
            )
    
    def get_player(self, jersey: int) -> Optional[PlayerStats]:
        """Get player by jersey number from either team"""
        if jersey in self.team_a.players:
            return self.team_a.players[jersey]
        if jersey in self.team_b.players:
            return self.team_b.players[jersey]
        return None
    
    def record_action(
        self,
        jersey: int,
        action: str,
        success: bool = True,
        frame: int = 0,
        timestamp_ms: int = 0
    ) -> None:
        """
        Record a player action.
        
        Args:
            jersey: Jersey number (1-99)
            action: Action type (catch, throw, jump_throw, step_throw, block, point, foul)
            success: Whether the action was successful
            frame: Frame number in video
            timestamp_ms: Timestamp in milliseconds
        """
        player = self.get_player(jersey)
        
        # Auto-create player if not in roster
        if player is None:
            self.team_a.players[jersey] = PlayerStats(
                jersey_number=jersey,
                name=f"Player #{jersey}",
                team="Unknown"
            )
            player = self.team_a.players[jersey]
        
        # Record action
        if action == "catch":
            player.catch_attempts += 1
            if success:
                player.catches += 1
        elif action == "throw":
            player.throw_attempts += 1
            if success:
                player.throws += 1
        elif action == "jump_throw":
            player.throw_attempts += 1
            if success:
                player.jump_throws += 1
        elif action == "step_throw":
            player.throw_attempts += 1
            if success:
                player.step_throws += 1
        elif action == "block":
            player.block_attempts += 1
            if success:
                player.blocks += 1
        elif action == "point":
            player.points += 1
        elif action == "foul":
            player.fouls += 1
        elif action == "dwell_foul":
            player.fouls += 1
            player.dwell_time_fouls += 1
        elif action == "step_foul":
            player.fouls += 1
            player.step_fouls += 1
        
        # Log action
        self.action_log.append({
            "jersey": jersey,
            "name": player.name,
            "action": action,
            "success": success,
            "frame": frame,
            "timestamp_ms": timestamp_ms
        })
    
    def generate_report(self) -> dict:
        """Generate full game statistics report"""
        return {
            "game_id": self.game_id,
            "team_a": self.team_a.to_dict(),
            "team_b": self.team_b.to_dict(),
            "action_count": len(self.action_log)
        }
    
    def generate_summary_table(self) -> str:
        """Generate a formatted summary table"""
        lines = []
        lines.append("=" * 80)
        lines.append(f"  GAME STATISTICS: {self.game_id}")
        lines.append("=" * 80)
        
        for team in [self.team_a, self.team_b]:
            lines.append(f"\n📊 {team.name}")
            lines.append("-" * 70)
            lines.append(f"{'#':<4} {'שם':<15} {'תפיסות':<10} {'זריקות':<10} {'חסימות':<10} {'נקודות':<10} {'%קבוצה':<10}")
            lines.append("-" * 70)
            
            for player in sorted(team.players.values(), key=lambda x: x.points, reverse=True):
                team_pct = team.get_player_percentage(player.jersey_number, "point")
                lines.append(
                    f"{player.jersey_number:<4} "
                    f"{player.name:<15} "
                    f"{player.catches:<10} "
                    f"{player.throws + player.jump_throws + player.step_throws:<10} "
                    f"{player.blocks:<10} "
                    f"{player.points:<10} "
                    f"{team_pct:.1f}%"
                )
            
            lines.append("-" * 70)
            lines.append(
                f"{'סה\"כ':<20} "
                f"{team.total_catches:<10} "
                f"{team.total_throws:<10} "
                f"{team.total_blocks:<10} "
                f"{team.total_points:<10}"
            )
        
        lines.append("\n" + "=" * 80)
        return "\n".join(lines)
    
    def save_report(self, output_path: str) -> None:
        """Save full report to JSON file"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.generate_report(), f, ensure_ascii=False, indent=2)
    
    def save_action_log(self, output_path: str) -> None:
        """Save action log to JSON file"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.action_log, f, ensure_ascii=False, indent=2)


# Example usage
if __name__ == "__main__":
    # Create tracker
    tracker = GameStatsTracker("game_01")
    
    # Manually set up roster (normally loaded from file)
    tracker.team_a.name = "הכחולות"
    tracker.team_a.players[1] = PlayerStats(1, "שרה כהן", "הכחולות")
    tracker.team_a.players[5] = PlayerStats(5, "מיכל לוי", "הכחולות")
    tracker.team_a.players[7] = PlayerStats(7, "דנה רוזנברג", "הכחולות")
    
    tracker.team_b.name = "האדומות"
    tracker.team_b.players[3] = PlayerStats(3, "רונית אברהם", "האדומות")
    tracker.team_b.players[8] = PlayerStats(8, "יעל גולן", "האדומות")
    
    # Simulate some actions
    tracker.record_action(5, "catch", True, frame=100)
    tracker.record_action(5, "throw", True, frame=130)
    tracker.record_action(3, "catch", True, frame=145)
    tracker.record_action(3, "throw", True, frame=175)
    tracker.record_action(1, "catch", True, frame=190)
    tracker.record_action(1, "point", True, frame=220)
    tracker.record_action(5, "catch", True, frame=300)
    tracker.record_action(5, "block", True, frame=320)
    
    # Print summary
    print(tracker.generate_summary_table())
