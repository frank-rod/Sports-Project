"""
Data Fetcher Service
Non-blocking auto-update service with rate limiting and debouncing
"""

import tkinter as tk
from typing import Optional, Callable, Dict
from datetime import datetime, timedelta
import threading
import logging

from api_client import SportsDataAPI
from game_state import GameState

logger = logging.getLogger(__name__)


class DataFetcher:
    """
    Auto-update service for game data

    Features:
    - Non-blocking 60s scheduler using root.after()
    - Rate limiting and debouncing
    - Respects manual overrides
    - Historical/Demo/Live modes
    """

    def __init__(self, root: tk.Tk, api_client: SportsDataAPI):
        """
        Initialize data fetcher

        Args:
            root (tk.Tk): Tkinter root for scheduling
            api_client (SportsDataAPI): API client
        """
        self.root = root
        self.api_client = api_client
        self.game_state: Optional[GameState] = None

        # Configuration
        self.update_interval = 60000  # 60 seconds in milliseconds
        self.min_request_interval = 5000  # Minimum 5s between requests

        # State
        self.is_running = False
        self.last_request_time: Optional[datetime] = None
        self.scheduled_job: Optional[str] = None
        self.data_mode = "LIVE"  # LIVE, HISTORICAL, DEMO

        # Callbacks
        self.on_update_callback: Optional[Callable] = None
        self.on_error_callback: Optional[Callable] = None

        # Rate limiting
        self.request_queue = []
        self.is_processing = False

    def set_game_state(self, game_state: GameState):
        """
        Set the game state to update

        Args:
            game_state (GameState): GameState instance
        """
        self.game_state = game_state

    def set_update_callback(self, callback: Callable):
        """Set callback for successful updates"""
        self.on_update_callback = callback

    def set_error_callback(self, callback: Callable):
        """Set callback for errors"""
        self.on_error_callback = callback

    def start(self):
        """Start auto-update loop"""
        if self.is_running:
            logger.warning("DataFetcher already running")
            return

        self.is_running = True
        logger.info("Starting data fetcher")
        self._schedule_next_update()

    def stop(self):
        """Stop auto-update loop"""
        if not self.is_running:
            return

        self.is_running = False

        # Cancel scheduled job
        if self.scheduled_job:
            self.root.after_cancel(self.scheduled_job)
            self.scheduled_job = None

        logger.info("Data fetcher stopped")

    def fetch_now(self):
        """Trigger immediate fetch (respecting rate limits)"""
        if self._can_make_request():
            self._do_fetch()
        else:
            logger.debug("Fetch request rate-limited")

    def set_mode(self, mode: str):
        """
        Set data source mode

        Args:
            mode (str): 'LIVE', 'HISTORICAL', or 'DEMO'
        """
        self.data_mode = mode.upper()
        logger.info(f"Data mode set to: {self.data_mode}")

    def _schedule_next_update(self):
        """Schedule the next update"""
        if not self.is_running:
            return

        self.scheduled_job = self.root.after(
            self.update_interval,
            self._on_scheduled_update
        )

    def _on_scheduled_update(self):
        """Handle scheduled update"""
        if not self.is_running:
            return

        # Fetch data
        self._do_fetch()

        # Schedule next
        self._schedule_next_update()

    def _can_make_request(self) -> bool:
        """Check if we can make an API request (rate limiting)"""
        if not self.last_request_time:
            return True

        elapsed = (datetime.now() - self.last_request_time).total_seconds() * 1000
        return elapsed >= self.min_request_interval

    def _do_fetch(self):
        """Execute fetch in background thread"""
        if not self.game_state:
            logger.warning("No game state set, skipping fetch")
            return

        # Mark request time
        self.last_request_time = datetime.now()

        # Run in thread to avoid blocking UI
        thread = threading.Thread(target=self._fetch_thread, daemon=True)
        thread.start()

    def _fetch_thread(self):
        """Fetch data in background thread"""
        try:
            if self.data_mode == "LIVE":
                data = self._fetch_live_data()
            elif self.data_mode == "HISTORICAL":
                data = self._fetch_historical_data()
            else:  # DEMO
                data = self._fetch_demo_data()

            # Update game state on main thread
            if data:
                self.root.after(0, self._process_update, data)

        except Exception as e:
            logger.error(f"Error fetching data: {e}", exc_info=True)
            self.root.after(0, self._handle_error, str(e))

    def _fetch_live_data(self) -> Optional[Dict]:
        """Fetch live data from API"""
        if not self.game_state or not self.game_state.game_id:
            return None

        # CRITICAL FIX: Ensure API client has correct sport set
        # This was causing NBA/MLB/NHL to fail when switching sports
        if self.game_state.sport and self.api_client.current_sport != self.game_state.sport:
            logger.info(f"DataFetcher: Syncing API client sport to {self.game_state.sport}")
            self.api_client.set_sport(self.game_state.sport)

        # Get all games
        games = self.api_client.get_live_scores()
        if not games:
            logger.warning(f"No games returned from API for {self.api_client.current_sport}")
            return None

        # Find our game
        for game in games:
            game_key = game.get('GameKey', game.get('GameID'))
            if game_key == self.game_state.game_id:
                logger.debug(f"Found game {game_key} in live data")
                return self.api_client.parse_game_data(game)

        logger.warning(f"Game {self.game_state.game_id} not found in {len(games)} games")
        return None

    def _fetch_historical_data(self) -> Optional[Dict]:
        """Fetch historical data"""
        try:
            import sys
            import os
            # Add parent directory to path to import demo_data
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
            import demo_data

            if not self.game_state or not self.game_state.game_id:
                return None

            # Get game from historical data
            game = demo_data.get_game_by_id(self.game_state.game_id)
            if game:
                logger.info(f"Loaded historical game: {game['game_id']}")
                return game

            # If not found, get random historical game
            historical_games = demo_data.get_historical_games()
            if historical_games:
                return historical_games[0]

            logger.warning("No historical data available")
            return None

        except Exception as e:
            logger.error(f"Error fetching historical data: {e}")
            return None

    def _fetch_demo_data(self) -> Optional[Dict]:
        """Return demo data"""
        try:
            import sys
            import os
            # Add parent directory to path to import demo_data
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
            import demo_data

            if self.game_state and self.game_state.game_id:
                # Try to get specific game
                game = demo_data.get_game_by_id(self.game_state.game_id)
                if game:
                    # Simulate slight progression
                    game = demo_data.simulate_game_progression(game, seconds_elapsed=60)
                    logger.debug(f"Updated demo game: {game['away_score']}-{game['home_score']}")
                    return game

            # Default: return first NFL demo game
            demo_games = demo_data.get_demo_games('NFL')
            if demo_games:
                return demo_games[0]

            logger.warning("No demo data available")
            return None

        except Exception as e:
            logger.error(f"Error fetching demo data: {e}")
            # Fallback to hardcoded demo
            return {
                'game_id': 'DEMO001',
                'sport': 'NFL',
                'status': 'InProgress',
                'quarter': 3,
                'time_remaining': '7:30',
                'home_team': 'KC',
                'away_team': 'BUF',
                'home_team_name': 'Kansas City Chiefs',
                'away_team_name': 'Buffalo Bills',
                'home_score': 24,
                'away_score': 21,
                'over_under': 47.5,
                'point_spread': -3.5,
                'stadium': 'Arrowhead Stadium',
                'date': datetime.now().isoformat()
            }

    def _process_update(self, data: Dict):
        """Process update on main thread"""
        if not self.game_state:
            return

        # Update game state
        self.game_state.update_from_api(data)

        # Notify callback
        if self.on_update_callback:
            try:
                self.on_update_callback(self.game_state)
            except Exception as e:
                logger.error(f"Error in update callback: {e}")

        logger.debug(f"Game state updated: {data.get('status')}")

    def _handle_error(self, error_msg: str):
        """Handle error on main thread"""
        if self.on_error_callback:
            try:
                self.on_error_callback(error_msg)
            except Exception as e:
                logger.error(f"Error in error callback: {e}")
