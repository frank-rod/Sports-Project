"""
Over/Under Simulation Module (Enhanced Version 2.0)
Calculates probabilities and forecasts for game totals with robust statistical methods
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
import logging

from sport_config import SportConfig, get_sport_config, TimeParser

logger = logging.getLogger(__name__)


class OverUnderSimulator:
    """Enhanced over/under probability calculator with multi-sport support"""

    def __init__(self, sport: str = 'NFL', simulations: int = 10000):
        """
        Initialize the simulator

        Args:
            sport (str): Sport name ('NFL', 'NBA', 'NHL', 'MLB')
            simulations (int): Number of Monte Carlo simulations
        """
        self.simulations = simulations
        self.sport = sport
        self.config = get_sport_config(sport)
        self.time_parser = TimeParser(self.config)

    def calculate_probability(
        self,
        current_score: int,
        over_under: float,
        status: Optional[str] = None,
        period: Optional[int] = None,
        time_remaining: Optional[str] = None,
        random_seed: Optional[int] = None
    ) -> Dict:
        """
        Calculate over/under probability with enhanced stability and confidence intervals

        Args:
            current_score (int): Current total score
            over_under (float): Over/under betting line
            status (Optional[str]): Game status (e.g., 'InProgress', 'Final')
            period (Optional[int]): Current period/quarter/inning
            time_remaining (Optional[str]): Time remaining (e.g., '10:00')
            random_seed (Optional[int]): Random seed for reproducibility

        Returns:
            Dict: Comprehensive probability metrics including confidence intervals
        """
        try:
            # Detect game state
            game_state = self.time_parser.detect_game_state(
                status, period, current_score, over_under
            )

            # Calculate progress
            progress = self.time_parser.calculate_progress(period, time_remaining)

            # Log inputs
            logger.info(
                f"Calculating probability: score={current_score}, O/U={over_under}, "
                f"state={game_state}, progress={progress:.1%}, period={period}, "
                f"time={time_remaining}"
            )

            # Handle different game states
            if game_state == 'final':
                return self._handle_final_game(current_score, over_under, progress)

            elif game_state == 'pre-game':
                return self._handle_pregame(current_score, over_under)

            else:  # in-progress or unknown (treat as in-progress)
                return self._calculate_live_probability(
                    current_score, over_under, progress, random_seed,
                    status, period, time_remaining
                )

        except Exception as e:
            logger.error(
                f"Error in probability calculation: {e}\n"
                f"Inputs: score={current_score}, O/U={over_under}, "
                f"status={status}, period={period}, time={time_remaining}",
                exc_info=True
            )
            return self._fallback_result(current_score, over_under, str(e))

    def _handle_final_game(self, current_score: int, over_under: float,
                          progress: float) -> Dict:
        """
        Handle completed games - return deterministic results

        Args:
            current_score (int): Final score
            over_under (float): O/U line
            progress (float): Should be 1.0

        Returns:
            Dict: Deterministic result
        """
        # Determine winner (handle pushes)
        if current_score > over_under:
            over_prob = 100.0
            under_prob = 0.0
            result = 'over'
        elif current_score < over_under:
            over_prob = 0.0
            under_prob = 100.0
            result = 'under'
        else:
            # Push - exact tie
            over_prob = 50.0
            under_prob = 50.0
            result = 'push'

        return {
            # Main metrics
            'projected_final': float(current_score),
            'over_probability_pct': over_prob,
            'under_probability_pct': under_prob,
            'game_progress_pct': 100.0,

            # Confidence intervals (no variance - game is done)
            'confidence_interval_5': float(current_score),
            'confidence_interval_95': float(current_score),
            'standard_deviation': 0.0,

            # Context
            'current_score': current_score,
            'over_under_line': over_under,
            'game_state': 'final',
            'confidence_level': 'certain',
            'result': result,

            # No warnings
            'warning': None
        }

    def _handle_pregame(self, current_score: int, over_under: float) -> Dict:
        """
        Handle pre-game state - return 50/50 probabilities

        Args:
            current_score (int): Should be 0
            over_under (float): O/U line

        Returns:
            Dict: Pre-game probabilities
        """
        # For pre-game, use the O/U line as projection with full uncertainty
        base_std = self.config.base_std_dev

        return {
            # Main metrics (50/50 before game starts)
            'projected_final': over_under,
            'over_probability_pct': 50.0,
            'under_probability_pct': 50.0,
            'game_progress_pct': 0.0,

            # Wide confidence intervals (full uncertainty)
            'confidence_interval_5': max(0, over_under - 1.645 * base_std),
            'confidence_interval_95': over_under + 1.645 * base_std,
            'standard_deviation': base_std,

            # Context
            'current_score': current_score,
            'over_under_line': over_under,
            'game_state': 'pre-game',
            'confidence_level': 'very low',

            # No warnings
            'warning': None
        }

    def _calculate_live_probability(
        self,
        current_score: int,
        over_under: float,
        progress: float,
        random_seed: Optional[int],
        status: Optional[str],
        period: Optional[int],
        time_remaining: Optional[str]
    ) -> Dict:
        """
        Calculate probability for in-progress game using Monte Carlo simulation

        Args:
            current_score (int): Current total score
            over_under (float): O/U line
            progress (float): Game progress (0-1)
            random_seed (Optional[int]): Random seed
            status (Optional[str]): Game status
            period (Optional[int]): Current period
            time_remaining (Optional[str]): Time remaining

        Returns:
            Dict: Simulation results with confidence intervals
        """
        # Ensure progress is valid
        progress = max(0.0, min(1.0, progress))

        # Calculate projected final score using weighted blending
        projected_final = self._calculate_projected_final(
            current_score, over_under, progress
        )

        # Calculate realistic variance using square root decay
        current_std = self._calculate_variance(progress)

        # Adjust O/U line to prevent pushes (if whole number)
        adjusted_ou = over_under + 0.5 if over_under % 1 == 0 else over_under

        # Run Monte Carlo simulation
        rng = np.random.RandomState(random_seed) if random_seed else np.random

        simulated_finals = rng.normal(
            loc=projected_final,
            scale=max(current_std, 0.1),  # Minimum std of 0.1
            size=self.simulations
        )

        # Ensure simulated scores don't go below current score
        simulated_finals = np.maximum(simulated_finals, current_score)

        # Calculate probabilities
        over_count = np.sum(simulated_finals > adjusted_ou)
        under_count = np.sum(simulated_finals < adjusted_ou)
        push_count = self.simulations - over_count - under_count

        over_prob = (over_count / self.simulations) * 100
        under_prob = (under_count / self.simulations) * 100

        # Calculate confidence intervals
        ci_5 = np.percentile(simulated_finals, 5)
        ci_95 = np.percentile(simulated_finals, 95)

        # Determine confidence level
        confidence_level = self._determine_confidence_level(progress)

        # Check for warnings
        warning = None
        if progress < 0.1:
            warning = "Very early in game - low confidence"
        elif current_std < 1.0:
            warning = "Late in game - high confidence"

        return {
            # Main metrics
            'projected_final': round(projected_final, 1),
            'over_probability_pct': round(over_prob, 1),
            'under_probability_pct': round(under_prob, 1),
            'game_progress_pct': round(progress * 100, 1),

            # Confidence intervals
            'confidence_interval_5': round(ci_5, 1),
            'confidence_interval_95': round(ci_95, 1),
            'standard_deviation': round(current_std, 2),

            # Context
            'current_score': current_score,
            'over_under_line': over_under,
            'game_state': 'in-progress',
            'confidence_level': confidence_level,

            # Additional info
            'points_needed_over': round(max(0, adjusted_ou - current_score), 1),
            'points_needed_under': round(max(0, current_score - adjusted_ou), 1),
            'push_probability_pct': round((push_count / self.simulations) * 100, 1),

            # Warning if any
            'warning': warning,

            # Debug info (optional)
            'debug': {
                'status': status,
                'period': period,
                'time_remaining': time_remaining,
                'random_seed': random_seed
            } if random_seed else None
        }

    def _calculate_projected_final(self, current_score: int,
                                   over_under: float, progress: float) -> float:
        """
        Calculate projected final score using weighted blending

        Uses a blend of observed pace and O/U line to prevent wild projections
        early in games while still being responsive to actual scoring.

        Args:
            current_score (int): Current score
            over_under (float): O/U line
            progress (float): Game progress (0-1)

        Returns:
            float: Projected final score
        """
        # Prevent division by zero
        if progress < 0.01:
            return over_under

        # Calculate observed pace
        observed_pace = current_score / progress

        # Weighted blending: early game relies more on O/U, late game on pace
        # Use progress^2 to make the transition smoother
        weight_observed = progress ** 2
        weight_ou = 1 - weight_observed

        projected = (weight_observed * observed_pace) + (weight_ou * over_under)

        return projected

    def _calculate_variance(self, progress: float) -> float:
        """
        Calculate current standard deviation using square root decay

        Uncertainty decreases with sqrt(1-progress), which better models
        how variance actually decreases with more information.

        Args:
            progress (float): Game progress (0-1)

        Returns:
            float: Current standard deviation
        """
        base_std = self.config.base_std_dev

        # Square root decay (more realistic than linear)
        remaining_uncertainty = np.sqrt(1 - progress)
        current_std = base_std * remaining_uncertainty

        return max(current_std, 0.1)  # Minimum std of 0.1

    def _determine_confidence_level(self, progress: float) -> str:
        """
        Determine confidence level based on game progress

        Args:
            progress (float): Game progress (0-1)

        Returns:
            str: Confidence level description
        """
        if progress < 0.1:
            return 'very low'
        elif progress < 0.25:
            return 'low'
        elif progress < 0.5:
            return 'medium'
        elif progress < 0.75:
            return 'high'
        else:
            return 'very high'

    def _fallback_result(self, current_score: int, over_under: float,
                        error_msg: str) -> Dict:
        """
        Return safe fallback result when calculation fails

        Args:
            current_score (int): Current score
            over_under (float): O/U line
            error_msg (str): Error message

        Returns:
            Dict: Safe default result
        """
        logger.warning(f"Using fallback result due to error: {error_msg}")

        return {
            'projected_final': over_under,
            'over_probability_pct': 50.0,
            'under_probability_pct': 50.0,
            'game_progress_pct': 0.0,
            'confidence_interval_5': over_under - 10,
            'confidence_interval_95': over_under + 10,
            'standard_deviation': self.config.base_std_dev,
            'current_score': current_score,
            'over_under_line': over_under,
            'game_state': 'error',
            'confidence_level': 'none',
            'warning': f'Error occurred: {error_msg}',
        }

    def generate_probability_distribution(
        self,
        current_score: int,
        over_under: float,
        progress: float,
        projected_final: float,
        random_seed: Optional[int] = None
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate score distribution for visualization

        Args:
            current_score (int): Current score
            over_under (float): O/U line
            progress (float): Game progress
            projected_final (float): Projected final score
            random_seed (Optional[int]): Random seed

        Returns:
            Tuple[np.ndarray, np.ndarray]: (scores, probabilities)
        """
        current_std = self._calculate_variance(progress)

        # Generate range of possible scores
        min_score = max(current_score, projected_final - 3 * current_std)
        max_score = projected_final + 3 * current_std

        scores = np.linspace(min_score, max_score, 100)

        # Calculate probability density
        probabilities = np.exp(-0.5 * ((scores - projected_final) / current_std) ** 2)
        probabilities = probabilities / np.sum(probabilities)  # Normalize

        return scores, probabilities

    # Backward compatibility method (deprecated)
    def calculate_basic_probability(self, current_score: int, over_under: float,
                                    quarter: str, time_remaining: str) -> Dict:
        """
        DEPRECATED: Backward compatible method for old code

        Use calculate_probability() instead.
        """
        logger.warning("calculate_basic_probability is deprecated, use calculate_probability")

        # Convert quarter string to int
        try:
            period = int(quarter) if quarter and quarter.isdigit() else None
        except (ValueError, TypeError):
            period = None

        # Call new method
        result = self.calculate_probability(
            current_score=current_score,
            over_under=over_under,
            status='InProgress',
            period=period,
            time_remaining=time_remaining
        )

        # Map to old format
        return {
            'projected_final': result['projected_final'],
            'over_probability': result['over_probability_pct'],
            'under_probability': result['under_probability_pct'],
            'current_score': current_score,
            'over_under_line': over_under,
            'game_progress': result['game_progress_pct'],
            'points_needed_over': result.get('points_needed_over', 0),
            'points_needed_under': result.get('points_needed_under', 0)
        }
