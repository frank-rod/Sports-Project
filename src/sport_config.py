"""
Sport Configuration Module
Defines sport-specific parameters for different leagues
"""

from dataclasses import dataclass
from typing import Optional, Dict
import re


@dataclass
class SportConfig:
    """Configuration for a specific sport"""

    name: str
    total_periods: int  # Quarters, periods, or innings
    minutes_per_period: Optional[float]  # None for time-agnostic sports like MLB
    total_game_minutes: Optional[float]  # Total regulation time
    has_overtime: bool
    base_std_dev: float  # Base standard deviation for scoring
    time_based: bool  # True if time matters, False for innings-based

    # Period names (e.g., "Quarter", "Period", "Inning")
    period_name: str
    period_abbreviation: str

    # Special states
    halftime_names: list
    overtime_names: list
    final_names: list

    # API endpoints
    api_endpoints: Dict[str, str] = None  # Endpoint mappings

    # Contextual metrics available for this sport
    contextual_metrics: Dict[str, Dict] = None  # metric_name -> {type, range, default}

    def __post_init__(self):
        """Calculate total game minutes if not provided"""
        if self.time_based and self.total_game_minutes is None:
            if self.minutes_per_period is not None:
                self.total_game_minutes = self.total_periods * self.minutes_per_period

        # Set default endpoints if not provided
        if self.api_endpoints is None:
            self.api_endpoints = {}

        # Set default contextual metrics if not provided
        if self.contextual_metrics is None:
            self.contextual_metrics = {}


# Sport configuration definitions
SPORT_CONFIGS: Dict[str, SportConfig] = {
    'NFL': SportConfig(
        name='NFL',
        total_periods=4,
        minutes_per_period=15.0,
        total_game_minutes=60.0,
        has_overtime=True,
        base_std_dev=14.0,  # NFL games typically vary by ~14 points
        time_based=True,
        period_name='Quarter',
        period_abbreviation='Q',
        halftime_names=['Half', 'Halftime', 'HT'],
        overtime_names=['OT', 'Overtime', 'OT1', 'OT2'],
        final_names=['Final', 'F', 'FinalOvertime', 'Final/OT'],
        api_endpoints={
            'scores': '/scores/json/ScoresByWeek/{season}/{week}',
            'current_week': '/scores/json/CurrentWeek',
            'current_season': '/scores/json/CurrentSeason',
            'odds': '/odds/json/GameOddsByWeek/{season}/{week}',  # If available
        },
        contextual_metrics={
            'penalty_yards': {
                'type': 'int',
                'range': (0, 200),
                'default': 0,
                'label': 'Penalty Yards',
                'description': 'Total penalty yards (affects pace and scoring)',
                'api_field': None,  # Derive from detailed stats if available
                'weight': 0.05  # Impact on projection
            },
            'turnovers': {
                'type': 'int',
                'range': (0, 10),
                'default': 0,
                'label': 'Turnovers',
                'description': 'Total turnovers in game',
                'api_field': None,
                'weight': 0.1
            }
        }
    ),

    'NBA': SportConfig(
        name='NBA',
        total_periods=4,
        minutes_per_period=12.0,
        total_game_minutes=48.0,
        has_overtime=True,
        base_std_dev=12.0,  # NBA games vary less due to more possessions
        time_based=True,
        period_name='Quarter',
        period_abbreviation='Q',
        halftime_names=['Half', 'Halftime', 'HT'],
        overtime_names=['OT', 'Overtime', 'OT1', 'OT2', 'OT3'],
        final_names=['Final', 'F', 'Final/OT'],
        api_endpoints={
            'scores': '/scores/json/GamesByDate/{date}',
            'odds': '/odds/json/GameOddsByDate/{date}',
        },
        contextual_metrics={
            'foul_pace': {
                'type': 'float',
                'range': (0.0, 2.0),
                'default': 1.0,
                'label': 'Foul Pace',
                'description': 'Foul rate multiplier (higher = more fouls, slower game)',
                'api_field': None,  # Derive from foul counts if available
                'weight': 0.1
            },
            'pace': {
                'type': 'float',
                'range': (85.0, 110.0),
                'default': 97.0,
                'label': 'Pace',
                'description': 'Possessions per 48 minutes',
                'api_field': None,
                'weight': 0.15
            }
        }
    ),

    'NHL': SportConfig(
        name='NHL',
        total_periods=3,
        minutes_per_period=20.0,
        total_game_minutes=60.0,
        has_overtime=True,
        base_std_dev=2.5,  # NHL games are lower scoring
        time_based=True,
        period_name='Period',
        period_abbreviation='P',
        halftime_names=[],  # No halftime in hockey
        overtime_names=['OT', 'Overtime', 'SO'],  # SO = Shootout
        final_names=['Final', 'F', 'Final/OT', 'Final/SO'],
        api_endpoints={
            'scores': '/scores/json/GamesByDate/{date}',
            'odds': '/odds/json/GameOddsByDate/{date}',
        },
        contextual_metrics={
            'pp_minutes': {
                'type': 'float',
                'range': (0.0, 10.0),
                'default': 0.0,
                'label': 'Power-Play Minutes',
                'description': 'Total power-play time (increases variance)',
                'api_field': None,
                'weight': 0.15
            }
        }
    ),

    'MLB': SportConfig(
        name='MLB',
        total_periods=9,
        minutes_per_period=None,  # Innings are not time-based
        total_game_minutes=None,  # Baseball has no game clock
        has_overtime=True,  # Extra innings
        base_std_dev=3.5,  # Baseball total runs variance
        time_based=False,  # Innings-based, not time-based
        period_name='Inning',
        period_abbreviation='Inn',
        halftime_names=['Mid 5', 'Middle 5'],  # 7th inning stretch is traditional
        overtime_names=['Extra Innings', 'Extras'],
        final_names=['Final', 'F', 'Final/10', 'Final/11'],
        api_endpoints={
            'scores': '/scores/json/GamesByDate/{date}',
            'odds': '/odds/json/GameOddsByDate/{date}',
        },
        contextual_metrics={
            'pitcher_tiredness': {
                'type': 'int',
                'range': (0, 3),
                'default': 0,
                'label': 'Pitcher Tiredness',
                'description': '0=Fresh, 3=Exhausted (affects late innings)',
                'api_field': None,
                'weight': 0.2
            }
        }
    )
}


class TimeParser:
    """Robust time parser for various formats and sports"""

    def __init__(self, sport_config: SportConfig):
        """
        Initialize time parser

        Args:
            sport_config (SportConfig): Sport configuration
        """
        self.config = sport_config

    def parse_time_remaining(self, time_str: Optional[str]) -> Optional[int]:
        """
        Parse time remaining string to total seconds

        Args:
            time_str (Optional[str]): Time string (e.g., "10:00", "5:30", "End")

        Returns:
            Optional[int]: Total seconds remaining, or None if unparseable
        """
        if not time_str or not self.config.time_based:
            return None

        # Normalize the string
        time_str = str(time_str).strip()

        # Check for special states
        if time_str.upper() in ['END', 'FINAL', '0:00', '00:00']:
            return 0

        # Try to parse MM:SS format
        time_pattern = r'(\d+):(\d+)'
        match = re.search(time_pattern, time_str)

        if match:
            minutes = int(match.group(1))
            seconds = int(match.group(2))
            return minutes * 60 + seconds

        # Try to parse just minutes
        minutes_pattern = r'^(\d+)$'
        match = re.search(minutes_pattern, time_str)
        if match:
            return int(match.group(1)) * 60

        return None

    def calculate_progress(self, period: Optional[int],
                          time_remaining: Optional[str]) -> float:
        """
        Calculate game progress as a percentage (0.0 to 1.0)

        Args:
            period (Optional[int]): Current period/quarter/inning number
            time_remaining (Optional[str]): Time remaining in current period

        Returns:
            float: Game progress (0.0 = start, 1.0 = complete)
        """
        try:
            # Handle None or invalid period
            if period is None or period < 1:
                return 0.0

            # For time-based sports
            if self.config.time_based:
                return self._calculate_time_based_progress(period, time_remaining)
            else:
                # For innings-based sports (like MLB)
                return self._calculate_innings_based_progress(period)

        except Exception:
            # Safe fallback: estimate based on period only
            if period and period > 0:
                completed_periods = max(0, period - 1)
                return min(1.0, completed_periods / self.config.total_periods)
            return 0.0

    def _calculate_time_based_progress(self, period: int,
                                       time_remaining: Optional[str]) -> float:
        """Calculate progress for time-based sports"""
        period_minutes = self.config.minutes_per_period or 15.0
        total_minutes = self.config.total_game_minutes or 60.0

        # Calculate base progress from completed periods
        completed_periods = max(0, period - 1)
        base_progress = (completed_periods * period_minutes) / total_minutes

        # Parse time remaining in current period
        seconds_remaining = self.parse_time_remaining(time_remaining)

        if seconds_remaining is not None:
            # Calculate how much of current period is complete
            total_period_seconds = period_minutes * 60
            period_progress = 1 - (seconds_remaining / total_period_seconds)
            period_progress = max(0.0, min(1.0, period_progress))

            # Add current period contribution
            current_period_contribution = (period_progress * period_minutes) / total_minutes
            return min(1.0, base_progress + current_period_contribution)

        # If no time info, assume period just started
        return min(1.0, base_progress)

    def _calculate_innings_based_progress(self, inning: int) -> float:
        """Calculate progress for innings-based sports (MLB)"""
        # Each inning has two halves (top and bottom)
        # For simplicity, treat each inning as one unit
        completed_innings = max(0, inning - 1)
        progress = completed_innings / self.config.total_periods
        return min(1.0, progress)

    def detect_game_state(self, status: Optional[str],
                         period: Optional[int],
                         current_score: int,
                         over_under: float) -> str:
        """
        Detect current game state

        Args:
            status (Optional[str]): Game status from API
            period (Optional[int]): Current period
            current_score (int): Current total score
            over_under (float): Over/under line

        Returns:
            str: Game state ('pre-game', 'in-progress', 'final')
        """
        if not status:
            return 'unknown'

        status_upper = str(status).upper()

        # Check for final states
        for final_name in self.config.final_names:
            if final_name.upper() in status_upper:
                return 'final'

        # Check for pre-game states
        if status_upper in ['SCHEDULED', 'POSTPONED', 'DELAYED', 'PREGAME', 'PRE-GAME']:
            return 'pre-game'

        # Check for in-progress indicators
        if status_upper in ['INPROGRESS', 'IN PROGRESS', 'LIVE']:
            return 'in-progress'

        # Use period to determine state
        if period and period > 0:
            return 'in-progress'

        # Default to unknown
        return 'unknown'


def get_sport_config(sport: str) -> SportConfig:
    """
    Get configuration for a specific sport

    Args:
        sport (str): Sport name (e.g., 'NFL', 'NBA')

    Returns:
        SportConfig: Sport configuration

    Raises:
        KeyError: If sport is not supported
    """
    sport_upper = sport.upper()
    if sport_upper in SPORT_CONFIGS:
        return SPORT_CONFIGS[sport_upper]

    # Default to NFL if sport not found
    return SPORT_CONFIGS['NFL']
