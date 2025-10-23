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
    """Client for interacting with SportsData.io API - Multi-sport support"""

    # Sport-specific base URLs
    SPORT_BASE_URLS = {
        'NFL': 'https://api.sportsdata.io/v3/nfl',
        'NBA': 'https://api.sportsdata.io/v3/nba',
        'MLB': 'https://api.sportsdata.io/v3/mlb',
        'NHL': 'https://api.sportsdata.io/v3/nhl'
    }

    # Sport-specific endpoint patterns
    SPORT_ENDPOINTS = {
        'NFL': {
            'current_season': '/scores/json/CurrentSeason',
            'current_week': '/scores/json/CurrentWeek',
            'scores': '/scores/json/ScoresByWeek/{season}/{week}',
        },
        'NBA': {
            'current_season': '/scores/json/CurrentSeason',
            'scores_today': '/scores/json/ScoresBasic/{date}',  # date format: 2024-JAN-15
            'scores': '/scores/json/GamesByDate/{date}',
        },
        'MLB': {
            'current_season': '/scores/json/CurrentSeason',
            'scores_today': '/scores/json/ScoresBasic/{date}',
            'scores': '/scores/json/GamesByDate/{date}',
        },
        'NHL': {
            'current_season': '/scores/json/CurrentSeason',
            'scores_today': '/scores/json/ScoresBasic/{date}',
            'scores': '/scores/json/GamesByDate/{date}',
        }
    }

    def __init__(self, api_key: str, sport: str = "NFL"):
        """
        Initialize the API client

        Args:
            api_key (str): SportsData.io API key
            sport (str): Sport name (NFL, NBA, MLB, NHL)
        """
        self.api_key = api_key
        self.current_sport = sport.upper()
        self.base_url = self.SPORT_BASE_URLS.get(self.current_sport, self.SPORT_BASE_URLS['NFL']).rstrip('/')
        self.headers = {
            'Ocp-Apim-Subscription-Key': self.api_key
        }
        logger.info(f"API client initialized for {self.current_sport}")

    def set_sport(self, sport: str):
        """
        Change the current sport

        Args:
            sport (str): Sport name (NFL, NBA, MLB, NHL)
        """
        sport = sport.upper()
        if sport in self.SPORT_BASE_URLS:
            self.current_sport = sport
            self.base_url = self.SPORT_BASE_URLS[sport].rstrip('/')
            logger.info(f"API client switched to {sport}")
        else:
            logger.warning(f"Unknown sport: {sport}, keeping {self.current_sport}")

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
        Get current live/in-progress games (sport-aware)

        Returns:
            Optional[List[Dict]]: List of live game data
        """
        if self.current_sport == 'NFL':
            # NFL uses week-based system
            season = self.get_current_season()
            week = self.get_current_week()
            logger.info(f"Fetching NFL scores for Season {season}, Week {week}")
            if season and week:
                return self.get_scores_by_week(season, week)
        else:
            # NBA, MLB, NHL use date-based system
            # CRITICAL FIX: Different sports need different endpoints due to API bugs
            # - NBA: ScoresBasic (GamesByDate returns inflated scores +19 points)
            # - NHL: GamesByDate (ScoresBasic returns wrong scores, shows 0-1 instead of 3-11)
            # - MLB: GamesByDate (default, ScoresBasic not tested)
            today = datetime.now().strftime('%Y-%b-%d').upper()  # Format: 2025-OCT-20

            if self.current_sport == 'NBA':
                # NBA uses ScoresBasic for accurate scores
                endpoint = f'/scores/json/ScoresBasic/{today}'
            else:
                # NHL and MLB use GamesByDate
                endpoint = f'/scores/json/GamesByDate/{today}'

            logger.info(f"Fetching {self.current_sport} scores for date: {today}")
            logger.info(f"API endpoint: {self.base_url}{endpoint}")

            result = self._make_request(endpoint)

            if result is None:
                logger.error(f"API returned None for {self.current_sport} on {today}")
            elif isinstance(result, list):
                logger.info(f"API returned {len(result)} games for {self.current_sport}")
            else:
                logger.warning(f"API returned unexpected type: {type(result)}")

            return result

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
        Parse and extract relevant game information (sport-aware)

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

        # Get game status
        status = game.get('Status', 'Unknown')

        # Sport-aware period/time parsing
        period = game.get('Quarter', game.get('Period', game.get('Inning', 'N/A')))

        # CRITICAL FIX: Parse time from TimeRemainingMinutes and TimeRemainingSeconds
        # API doesn't provide 'TimeRemaining' as a single field
        time_min = game.get('TimeRemainingMinutes')
        time_sec = game.get('TimeRemainingSeconds')

        if time_min is not None and time_sec is not None:
            # Format as MM:SS (e.g., "2:45", "0:38")
            time_remaining = f"{time_min}:{time_sec:02d}"
        else:
            # Check for legacy TimeRemaining field (fallback)
            time_remaining = game.get('TimeRemaining', 'N/A')

        # For MLB, handle outs instead of time
        if self.current_sport == 'MLB':
            outs = game.get('Outs', 0)
            inning_half = game.get('InningHalf', 'Top')
            time_remaining = f"{inning_half} {outs} out{'s' if outs != 1 else ''}"
            period = game.get('Inning', period)

        # Handle final games - set period and time to None
        if status in ['Final', 'F', 'FinalOvertime']:
            period = None
            time_remaining = None

        # Get scores - sport-specific field names
        # Most sports use AwayTeamScore/HomeTeamScore
        # MLB uses AwayTeamRuns/HomeTeamRuns
        away_score = game.get('AwayTeamScore', game.get('AwayScore', game.get('AwayTeamRuns', 0)))
        home_score = game.get('HomeTeamScore', game.get('HomeScore', game.get('HomeTeamRuns', 0)))

        # Calculate current_total for final games if scores exist
        current_total = None
        if status in ['Final', 'F', 'FinalOvertime'] and away_score is not None and home_score is not None:
            current_total = away_score + home_score

        # Get betting lines (may be None/0 for final games)
        over_under = game.get('OverUnder', None)
        point_spread = game.get('PointSpread', None)

        # Convert 0 to None for cleaner handling
        if over_under == 0:
            over_under = None
        if point_spread == 0:
            point_spread = None

        return {
            'game_id': game.get('GameKey', game.get('GameID', 'N/A')),
            'sport': self.current_sport,
            'status': status,
            'date': game.get('Date', game.get('DateTime', 'N/A')),
            'away_team': away_team,
            'home_team': home_team,
            'away_score': away_score,
            'home_score': home_score,
            'current_total': current_total,
            'quarter': period,
            'time_remaining': time_remaining,
            'over_under': over_under,
            'point_spread': point_spread,
            'away_team_name': away_team_name,
            'home_team_name': home_team_name,
            'stadium': stadium,
            'weather': game.get('Weather') if game.get('Weather') else None
        }
