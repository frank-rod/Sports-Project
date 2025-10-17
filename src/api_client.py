"""
API Client for SportsData.io
Handles all API communications and data retrieval
"""

import requests
import logging
from typing import Dict, List, Optional
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SportsDataAPI:
    """Client for interacting with SportsData.io API"""

    def __init__(self, api_key: str, base_url: str = "https://api.sportsdata.io/v3/nfl"):
        """
        Initialize the API client

        Args:
            api_key (str): SportsData.io API key
            base_url (str): Base URL for the API
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.headers = {
            'Ocp-Apim-Subscription-Key': self.api_key
        }

    def _make_request(self, endpoint: str) -> Optional[Dict]:
        """
        Make a GET request to the API

        Args:
            endpoint (str): API endpoint (e.g., '/scores/json/ScoresByWeek/2024/1')

        Returns:
            Optional[Dict]: JSON response or None if error
        """
        url = f"{self.base_url}{endpoint}"

        try:
            logger.info(f"Making API request to: {endpoint}")
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            return None

    def get_current_season(self) -> Optional[int]:
        """
        Get the current NFL season year

        Returns:
            Optional[int]: Current season year
        """
        data = self._make_request('/scores/json/CurrentSeason')
        if data:
            # API returns an integer directly
            if isinstance(data, int):
                return data
            # Or it might be a dict with 'Season' key
            elif isinstance(data, dict):
                return data.get('Season', datetime.now().year)
        return datetime.now().year

    def get_current_week(self) -> Optional[int]:
        """
        Get the current NFL week

        Returns:
            Optional[int]: Current week number
        """
        data = self._make_request('/scores/json/CurrentWeek')
        if data:
            # API returns an integer directly
            if isinstance(data, int):
                return data
            # Or it might be a dict with 'Week' key
            elif isinstance(data, dict):
                return data.get('Week', 1)
        return 1

    def get_scores_by_week(self, season: int, week: int) -> Optional[List[Dict]]:
        """
        Get game scores for a specific week

        Args:
            season (int): Season year (e.g., 2024)
            week (int): Week number (1-18)

        Returns:
            Optional[List[Dict]]: List of game data
        """
        endpoint = f'/scores/json/ScoresByWeek/{season}/{week}'
        return self._make_request(endpoint)

    def get_live_scores(self) -> Optional[List[Dict]]:
        """
        Get current live/in-progress games

        Returns:
            Optional[List[Dict]]: List of live game data
        """
        # First get current season and week
        season = self.get_current_season()
        week = self.get_current_week()

        if season and week:
            return self.get_scores_by_week(season, week)
        return None

    def get_team_stats(self, season: int) -> Optional[List[Dict]]:
        """
        Get team statistics for the season

        Args:
            season (int): Season year

        Returns:
            Optional[List[Dict]]: List of team statistics
        """
        endpoint = f'/scores/json/TeamSeasonStats/{season}'
        return self._make_request(endpoint)

    def parse_game_data(self, game: Dict) -> Dict:
        """
        Parse and extract relevant game information

        Args:
            game (Dict): Raw game data from API

        Returns:
            Dict: Parsed game information
        """
        # Get team abbreviations (these always exist in API response)
        away_team = game.get('AwayTeam', 'AWAY')
        home_team = game.get('HomeTeam', 'HOME')

        # Full team names may not be in API response - use abbreviations as fallback
        away_team_name = game.get('AwayTeamName', away_team)
        home_team_name = game.get('HomeTeamName', home_team)

        # Handle stadium details
        stadium = 'N/A'
        if game.get('StadiumDetails'):
            stadium = game.get('StadiumDetails', {}).get('Name', 'N/A')
        elif game.get('Stadium'):
            stadium = game.get('Stadium')

        return {
            'game_id': game.get('GameKey', 'N/A'),
            'status': game.get('Status', 'Unknown'),
            'date': game.get('Date', 'N/A'),
            'away_team': away_team,
            'home_team': home_team,
            'away_score': game.get('AwayScore', 0),
            'home_score': game.get('HomeScore', 0),
            'quarter': game.get('Quarter', 'N/A'),
            'time_remaining': game.get('TimeRemaining', 'N/A'),
            'over_under': game.get('OverUnder', 0),
            'point_spread': game.get('PointSpread', 0),
            'away_team_name': away_team_name,
            'home_team_name': home_team_name,
            'stadium': stadium
        }
