#!/usr/bin/env python3
"""
Demo Data - Sample Game Scenarios
Provides realistic game scenarios for testing and demonstration
"""

from typing import Dict, List
from datetime import datetime, timedelta

# Demo game scenarios for each sport
DEMO_GAMES = {
    'NFL': [
        {
            'game_id': 'NFL_DEMO_1',
            'sport': 'NFL',
            'status': 'InProgress',
            'away_team': 'KC',
            'home_team': 'BUF',
            'away_team_name': 'Kansas City Chiefs',
            'home_team_name': 'Buffalo Bills',
            'away_score': 28,
            'home_score': 24,
            'quarter': 3,
            'time_remaining': '7:23',
            'over_under': 52.5,
            'point_spread': -2.5,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'Highmark Stadium',
            'weather': 'Clear, 45°F',
            'contextual': {
                'nfl_penalty_yards': 85,
                'nfl_turnovers': 3,
            }
        },
        {
            'game_id': 'NFL_DEMO_2',
            'sport': 'NFL',
            'status': 'InProgress',
            'away_team': 'SF',
            'home_team': 'DAL',
            'away_team_name': 'San Francisco 49ers',
            'home_team_name': 'Dallas Cowboys',
            'away_score': 17,
            'home_score': 14,
            'quarter': 2,
            'time_remaining': '3:45',
            'over_under': 48.5,
            'point_spread': -3.0,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'AT&T Stadium',
            'weather': 'Dome',
            'contextual': {
                'nfl_penalty_yards': 120,
                'nfl_turnovers': 5,
            }
        },
        {
            'game_id': 'NFL_DEMO_3',
            'sport': 'NFL',
            'status': 'Scheduled',
            'away_team': 'LAR',
            'home_team': 'SEA',
            'away_team_name': 'Los Angeles Rams',
            'home_team_name': 'Seattle Seahawks',
            'away_score': 0,
            'home_score': 0,
            'quarter': None,
            'time_remaining': None,
            'over_under': 44.5,
            'point_spread': -6.0,
            'date': (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
            'stadium': 'Lumen Field',
            'weather': 'Rain expected',
        },
        {
            'game_id': 'NFL_DEMO_4',
            'sport': 'NFL',
            'status': 'Final',
            'away_team': 'GB',
            'home_team': 'CHI',
            'away_team_name': 'Green Bay Packers',
            'home_team_name': 'Chicago Bears',
            'away_score': 27,
            'home_score': 24,
            'quarter': None,
            'time_remaining': None,
            'over_under': 47.5,
            'point_spread': -5.5,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'Soldier Field',
            'weather': 'Cloudy, 38°F',
        },
        {
            'game_id': 'NFL_DEMO_5',
            'sport': 'NFL',
            'status': 'FinalOvertime',
            'away_team': 'DEN',
            'home_team': 'LV',
            'away_team_name': 'Denver Broncos',
            'home_team_name': 'Las Vegas Raiders',
            'away_score': 31,
            'home_score': 28,
            'quarter': None,
            'time_remaining': None,
            'over_under': 0,  # No O/U line available
            'point_spread': 0,  # No spread available
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'Allegiant Stadium',
            'weather': 'Dome',
        },
        {
            'game_id': 'NFL_DEMO_6',
            'sport': 'NFL',
            'status': 'OT',
            'away_team': 'MIA',
            'home_team': 'NYJ',
            'away_team_name': 'Miami Dolphins',
            'home_team_name': 'New York Jets',
            'away_score': 27,
            'home_score': 27,
            'quarter': 5,  # Overtime quarter
            'time_remaining': '8:42',
            'over_under': 44.5,
            'point_spread': -3.0,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'MetLife Stadium',
            'weather': 'Clear, 52°F',
            'contextual': {
                'nfl_penalty_yards': 95,
                'nfl_turnovers': 2,
            }
        },
    ],
    'NBA': [
        {
            'game_id': 'NBA_DEMO_1',
            'sport': 'NBA',
            'status': 'InProgress',
            'away_team': 'LAL',
            'home_team': 'BOS',
            'away_team_name': 'Los Angeles Lakers',
            'home_team_name': 'Boston Celtics',
            'away_score': 92,
            'home_score': 88,
            'quarter': 3,
            'time_remaining': '6:15',
            'over_under': 225.5,
            'point_spread': -4.5,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'TD Garden',
            'contextual': {
                'nba_foul_pace': 1.3,
                'nba_pace': 102.5,
            }
        },
        {
            'game_id': 'NBA_DEMO_2',
            'sport': 'NBA',
            'status': 'InProgress',
            'away_team': 'GSW',
            'home_team': 'PHX',
            'away_team_name': 'Golden State Warriors',
            'home_team_name': 'Phoenix Suns',
            'away_score': 115,
            'home_score': 110,
            'quarter': 4,
            'time_remaining': '2:30',
            'over_under': 232.5,
            'point_spread': -2.0,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'Footprint Center',
            'contextual': {
                'nba_foul_pace': 0.8,
                'nba_pace': 108.0,
            }
        },
    ],
    'MLB': [
        {
            'game_id': 'MLB_DEMO_1',
            'sport': 'MLB',
            'status': 'InProgress',
            'away_team': 'NYY',
            'home_team': 'BOS',
            'away_team_name': 'New York Yankees',
            'home_team_name': 'Boston Red Sox',
            'away_score': 4,
            'home_score': 3,
            'quarter': 7,  # Inning
            'time_remaining': '2',  # Outs
            'over_under': 9.5,
            'point_spread': -1.5,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'Fenway Park',
            'contextual': {
                'mlb_pitcher_tiredness': 2.5,
            }
        },
        {
            'game_id': 'MLB_DEMO_2',
            'sport': 'MLB',
            'status': 'InProgress',
            'away_team': 'LAD',
            'home_team': 'SF',
            'away_team_name': 'Los Angeles Dodgers',
            'home_team_name': 'San Francisco Giants',
            'away_score': 2,
            'home_score': 2,
            'quarter': 5,
            'time_remaining': '1',
            'over_under': 7.5,
            'point_spread': -1.0,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'Oracle Park',
            'contextual': {
                'mlb_pitcher_tiredness': 1.0,
            }
        },
    ],
    'NHL': [
        {
            'game_id': 'NHL_DEMO_1',
            'sport': 'NHL',
            'status': 'InProgress',
            'away_team': 'TOR',
            'home_team': 'MTL',
            'away_team_name': 'Toronto Maple Leafs',
            'home_team_name': 'Montreal Canadiens',
            'away_score': 3,
            'home_score': 2,
            'quarter': 2,  # Period
            'time_remaining': '8:45',
            'over_under': 6.5,
            'point_spread': -1.5,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'Bell Centre',
            'contextual': {
                'nhl_pp_minutes': 6.0,
            }
        },
        {
            'game_id': 'NHL_DEMO_2',
            'sport': 'NHL',
            'status': 'InProgress',
            'away_team': 'TB',
            'home_team': 'FLA',
            'away_team_name': 'Tampa Bay Lightning',
            'home_team_name': 'Florida Panthers',
            'away_score': 1,
            'home_score': 1,
            'quarter': 1,
            'time_remaining': '12:30',
            'over_under': 6.0,
            'point_spread': -0.5,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'stadium': 'FLA Live Arena',
            'contextual': {
                'nhl_pp_minutes': 2.0,
            }
        },
    ],
}

# Historical game scenarios (completed games for backtesting)
HISTORICAL_GAMES = {
    'NFL': [
        {
            'game_id': 'NFL_HIST_1',
            'sport': 'NFL',
            'status': 'Final',
            'away_team': 'KC',
            'home_team': 'PHI',
            'away_team_name': 'Kansas City Chiefs',
            'home_team_name': 'Philadelphia Eagles',
            'away_score': 38,
            'home_score': 35,
            'quarter': 4,
            'time_remaining': '0:00',
            'over_under': 51.5,
            'point_spread': -1.5,
            'date': '2023-02-12',
            'stadium': 'State Farm Stadium',
            'weather': 'Dome',
            'final_result': 'OVER',  # 73 > 51.5
        },
    ],
    'NBA': [
        {
            'game_id': 'NBA_HIST_1',
            'sport': 'NBA',
            'status': 'Final',
            'away_team': 'DEN',
            'home_team': 'MIA',
            'away_team_name': 'Denver Nuggets',
            'home_team_name': 'Miami Heat',
            'away_score': 108,
            'home_score': 95,
            'quarter': 4,
            'time_remaining': '0:00',
            'over_under': 215.5,
            'point_spread': -8.5,
            'date': '2023-06-12',
            'stadium': 'Ball Arena',
            'final_result': 'UNDER',  # 203 < 215.5
        },
    ],
}


def get_demo_games(sport: str = None) -> List[Dict]:
    """
    Get demo game scenarios

    Args:
        sport: Optional sport filter ('NFL', 'NBA', 'MLB', 'NHL')

    Returns:
        List of game dictionaries
    """
    if sport:
        return DEMO_GAMES.get(sport.upper(), [])

    # Return all sports
    all_games = []
    for games in DEMO_GAMES.values():
        all_games.extend(games)
    return all_games


def get_historical_games(sport: str = None) -> List[Dict]:
    """
    Get historical game scenarios for backtesting

    Args:
        sport: Optional sport filter

    Returns:
        List of completed game dictionaries
    """
    if sport:
        return HISTORICAL_GAMES.get(sport.upper(), [])

    all_games = []
    for games in HISTORICAL_GAMES.values():
        all_games.extend(games)
    return all_games


def get_game_by_id(game_id: str) -> Dict:
    """
    Get a specific game by ID

    Args:
        game_id: Game identifier

    Returns:
        Game dictionary or None if not found
    """
    # Search demo games
    for games in DEMO_GAMES.values():
        for game in games:
            if game['game_id'] == game_id:
                return game.copy()

    # Search historical games
    for games in HISTORICAL_GAMES.values():
        for game in games:
            if game['game_id'] == game_id:
                return game.copy()

    return None


def simulate_game_progression(game: Dict, seconds_elapsed: int = 0) -> Dict:
    """
    Simulate game progression for demo purposes

    Args:
        game: Game dictionary
        seconds_elapsed: Seconds to advance the game

    Returns:
        Updated game dictionary
    """
    import random

    if game['status'] != 'InProgress':
        return game

    # Simple simulation: add random points based on time
    if seconds_elapsed > 0:
        sport = game['sport']

        if sport == 'NFL':
            # NFL: ~3 points per minute
            points_per_minute = 0.5
            total_points = int(seconds_elapsed / 60 * points_per_minute * random.uniform(0.5, 1.5))

        elif sport == 'NBA':
            # NBA: ~2 points per minute
            points_per_minute = 2.0
            total_points = int(seconds_elapsed / 60 * points_per_minute * random.uniform(0.8, 1.2))

        elif sport == 'MLB':
            # MLB: ~0.5 runs per inning
            points_per_inning = 0.5
            total_points = int(seconds_elapsed / 1200 * points_per_inning * random.uniform(0.5, 2.0))

        elif sport == 'NHL':
            # NHL: ~0.5 goals per period
            goals_per_period = 0.5
            total_points = int(seconds_elapsed / 1200 * goals_per_period * random.uniform(0.5, 2.0))

        # Distribute points randomly between teams
        away_points = random.randint(0, total_points)
        home_points = total_points - away_points

        game['away_score'] += away_points
        game['home_score'] += home_points

    return game


# Demo scenarios with specific contexts
DEMO_SCENARIOS = {
    'high_scoring': {
        'name': 'High Scoring Game',
        'description': 'Fast-paced game trending over',
        'game_id': 'NFL_DEMO_1',
        'contextual_override': {
            'nfl_penalty_yards': 150,  # Lots of penalties
            'market_signal': 0.7,  # Sharps betting over
        }
    },
    'low_scoring': {
        'name': 'Defensive Battle',
        'description': 'Low scoring game trending under',
        'game_id': 'NFL_DEMO_2',
        'contextual_override': {
            'nfl_turnovers': 6,  # High turnovers
            'market_signal': -0.8,  # Sharps betting under
        }
    },
    'close_game': {
        'name': 'Nail Biter',
        'description': 'Very close to O/U line',
        'game_id': 'NBA_DEMO_2',
        'contextual_override': {
            'nba_foul_pace': 1.8,  # Lots of fouls slowing game
            'market_signal': 0.0,  # No clear signal
        }
    },
}


def get_demo_scenario(scenario_name: str) -> Dict:
    """
    Get a pre-configured demo scenario

    Args:
        scenario_name: Scenario identifier

    Returns:
        Scenario configuration
    """
    return DEMO_SCENARIOS.get(scenario_name)


if __name__ == '__main__':
    # Demo usage
    print("="*70)
    print("Demo Data Sample")
    print("="*70)

    print("\nNFL Demo Games:")
    for game in get_demo_games('NFL'):
        print(f"  {game['away_team']} @ {game['home_team']}: {game['away_score']}-{game['home_score']} ({game['status']})")

    print("\nNBA Demo Games:")
    for game in get_demo_games('NBA'):
        print(f"  {game['away_team']} @ {game['home_team']}: {game['away_score']}-{game['home_score']} ({game['status']})")

    print("\nDemo Scenarios:")
    for key, scenario in DEMO_SCENARIOS.items():
        print(f"  {scenario['name']}: {scenario['description']}")
