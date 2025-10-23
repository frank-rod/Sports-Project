"""
GameState Model - Centralized game data with field-level locking
Manages auto-update vs manual override behavior
"""

from typing import Optional, Dict, Any, Callable, Set
from datetime import datetime
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class FieldStatus(Enum):
    """Status of a field's data source"""
    AVAILABLE = "available"  # From API
    DERIVED = "derived"  # Calculated from other fields
    NOT_AVAILABLE = "not_available"  # Not provided by API
    MANUAL = "manual"  # User override


class GameState:
    """
    Unified game state model with auto-update and manual override support

    Features:
    - Field-level locking for manual overrides
    - Change tracking and notifications
    - Support for None values with status tracking
    - Observer pattern for UI updates
    """

    def __init__(self, game_id: Optional[str] = None):
        """Initialize game state"""
        self.game_id = game_id

        # Core fields
        self.sport: Optional[str] = None
        self.status: Optional[str] = None
        self.period: Optional[int] = None
        self.time_remaining: Optional[str] = None

        # Teams and scores
        self.home_team: Optional[str] = None
        self.away_team: Optional[str] = None
        self.home_team_name: Optional[str] = None
        self.away_team_name: Optional[str] = None
        self.home_score: int = 0
        self.away_score: int = 0

        # Betting lines
        self.current_total: int = 0
        self.ou_line: float = 0.0
        self.spread: float = 0.0
        self.juice: float = -110.0  # Default juice

        # Context
        self.venue: Optional[str] = None
        self.weather: Optional[str] = None
        self.date: Optional[str] = None

        # Contextual metrics (sport-specific)
        self.contextual: Dict[str, Any] = {
            'nba_foul_pace': None,
            'nfl_penalty_yards': None,
            'mlb_pitcher_tiredness': None,
            'nhl_pp_minutes': None,
            'market_signal': None
        }

        # Derived metrics (from simulation)
        self.derived: Dict[str, Any] = {
            'projected_total': None,
            'over_prob': None,
            'under_prob': None,
            'ci_low': None,
            'ci_high': None,
            'confidence_level': None
        }

        # Field locking system
        self._locked_fields: Set[str] = set()
        self._field_status: Dict[str, FieldStatus] = {}
        self._lock_timestamps: Dict[str, datetime] = {}

        # Observer pattern
        self._observers: Dict[str, list] = {}  # field -> [callbacks]
        self._global_observers: list = []  # Notified on any change

        # Last update timestamp
        self.last_api_update: Optional[datetime] = None

    def lock_field(self, field_name: str):
        """
        Lock a field for manual override

        Args:
            field_name (str): Field to lock
        """
        self._locked_fields.add(field_name)
        self._lock_timestamps[field_name] = datetime.now()
        self._field_status[field_name] = FieldStatus.MANUAL
        logger.info(f"Field locked: {field_name}")

    def unlock_field(self, field_name: str):
        """
        Unlock a field to allow auto-updates

        Args:
            field_name (str): Field to unlock
        """
        if field_name in self._locked_fields:
            self._locked_fields.remove(field_name)
            if field_name in self._lock_timestamps:
                del self._lock_timestamps[field_name]
            if field_name in self._field_status:
                del self._field_status[field_name]
            logger.info(f"Field unlocked: {field_name}")

    def is_locked(self, field_name: str) -> bool:
        """Check if a field is locked"""
        return field_name in self._locked_fields

    def get_field_status(self, field_name: str) -> FieldStatus:
        """Get the status of a field"""
        return self._field_status.get(field_name, FieldStatus.AVAILABLE)

    def set_field(self, field_name: str, value: Any,
                  status: Optional[FieldStatus] = None,
                  force: bool = False):
        """
        Set a field value with lock checking

        Args:
            field_name (str): Field name
            value (Any): Value to set
            status (Optional[FieldStatus]): Field status
            force (bool): Override lock (for manual edits)
        """
        # Check if field is locked
        if not force and self.is_locked(field_name):
            logger.debug(f"Field {field_name} is locked, skipping update")
            return

        # Set the value
        old_value = getattr(self, field_name, None)
        setattr(self, field_name, value)

        # Update status
        if status:
            self._field_status[field_name] = status

        # Notify observers if value changed
        if old_value != value:
            self._notify_observers(field_name, value)
            logger.debug(f"Field updated: {field_name} = {value}")

    def update_from_api(self, api_data: Dict[str, Any]):
        """
        Update state from API data, respecting locked fields

        Args:
            api_data (Dict): Parsed API data
        """
        # Map API fields to GameState fields
        field_mapping = {
            'sport': ('sport', FieldStatus.AVAILABLE),
            'status': ('status', FieldStatus.AVAILABLE),
            'period': ('period', FieldStatus.AVAILABLE),
            'time_remaining': ('time_remaining', FieldStatus.AVAILABLE),
            'home_team': ('home_team', FieldStatus.AVAILABLE),
            'away_team': ('away_team', FieldStatus.AVAILABLE),
            'home_team_name': ('home_team_name', FieldStatus.AVAILABLE),
            'away_team_name': ('away_team_name', FieldStatus.AVAILABLE),
            'home_score': ('home_score', FieldStatus.AVAILABLE),
            'away_score': ('away_score', FieldStatus.AVAILABLE),
            'over_under': ('ou_line', FieldStatus.AVAILABLE),
            'point_spread': ('spread', FieldStatus.AVAILABLE),
            'stadium': ('venue', FieldStatus.AVAILABLE),
            'date': ('date', FieldStatus.AVAILABLE),
            'weather': ('weather', FieldStatus.AVAILABLE),
        }

        # Update fields
        for api_key, (state_field, status) in field_mapping.items():
            if api_key in api_data:
                value = api_data[api_key]
                self.set_field(state_field, value, status)

        # Calculate derived fields
        self._calculate_current_total()

        # Update timestamp
        self.last_api_update = datetime.now()

        # Notify global observers
        for callback in self._global_observers:
            callback(self)

    def _calculate_current_total(self):
        """Calculate current total from scores"""
        total = (self.home_score or 0) + (self.away_score or 0)
        self.set_field('current_total', total, FieldStatus.DERIVED)

    def update_derived_metrics(self, simulation_result: Dict[str, Any]):
        """
        Update derived metrics from simulation

        Args:
            simulation_result (Dict): Simulation output
        """
        self.derived['projected_total'] = simulation_result.get('projected_final')
        self.derived['over_prob'] = simulation_result.get('over_probability_pct')
        self.derived['under_prob'] = simulation_result.get('under_probability_pct')
        self.derived['ci_low'] = simulation_result.get('confidence_interval_5')
        self.derived['ci_high'] = simulation_result.get('confidence_interval_95')
        self.derived['confidence_level'] = simulation_result.get('confidence_level')

        # Notify observers
        self._notify_observers('derived', self.derived)

    def observe_field(self, field_name: str, callback: Callable):
        """
        Register observer for a specific field

        Args:
            field_name (str): Field to observe
            callback (Callable): Function to call on change
        """
        if field_name not in self._observers:
            self._observers[field_name] = []
        self._observers[field_name].append(callback)

    def observe_all(self, callback: Callable):
        """
        Register observer for any change

        Args:
            callback (Callable): Function to call on any change
        """
        self._global_observers.append(callback)

    def _notify_observers(self, field_name: str, value: Any):
        """Notify observers of field change"""
        # Notify field-specific observers
        if field_name in self._observers:
            for callback in self._observers[field_name]:
                try:
                    callback(value)
                except Exception as e:
                    logger.error(f"Error in observer callback: {e}")

    def reset_all_locks(self):
        """Reset all manual overrides to live data"""
        self._locked_fields.clear()
        self._lock_timestamps.clear()
        # Reset status for all fields
        self._field_status = {}
        logger.info("All field locks reset")

    def get_state_dict(self) -> Dict[str, Any]:
        """Get complete state as dictionary"""
        return {
            'game_id': self.game_id,
            'sport': self.sport,
            'status': self.status,
            'period': self.period,
            'time_remaining': self.time_remaining,
            'home_team': self.home_team,
            'away_team': self.away_team,
            'home_team_name': self.home_team_name,
            'away_team_name': self.away_team_name,
            'home_score': self.home_score,
            'away_score': self.away_score,
            'current_total': self.current_total,
            'ou_line': self.ou_line,
            'spread': self.spread,
            'juice': self.juice,
            'venue': self.venue,
            'weather': self.weather,
            'date': self.date,
            'contextual': self.contextual.copy(),
            'derived': self.derived.copy(),
            'locked_fields': list(self._locked_fields),
            'last_update': self.last_api_update
        }

    def __repr__(self) -> str:
        """String representation"""
        return (f"GameState(game_id={self.game_id}, "
                f"sport={self.sport}, "
                f"{self.away_team} @ {self.home_team}, "
                f"total={self.current_total}, "
                f"ou={self.ou_line})")
