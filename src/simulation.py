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
        random_seed: Optional[int] = None,
        contextual_data: Optional[Dict] = None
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
            contextual_data (Optional[Dict]): Contextual adjustments (e.g., foul pace, penalties)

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
                    status, period, time_remaining, contextual_data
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
        Handle completed games - return deterministic results (bypass Monte Carlo)

        Args:
            current_score (int): Final score
            over_under (float): O/U line
            progress (float): Should be 1.0

        Returns:
            Dict: Deterministic result with final_total, is_push, and message
        """
        # Determine winner (handle pushes)
        is_push = False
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
            is_push = True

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

            # Final game specific keys
            'final_total': float(current_score),
            'is_push': is_push,
            'message': 'Game is final',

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
        time_remaining: Optional[str],
        contextual_data: Optional[Dict] = None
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
            contextual_data (Optional[Dict]): Contextual adjustments

        Returns:
            Dict: Simulation results with confidence intervals
        """
        # Ensure progress is valid
        progress = max(0.0, min(1.0, progress))

        # Extract ML weight and market intel from contextual data (Phase 3.2)
        ml_weight = contextual_data.get('ml_weight', 0.0) if contextual_data else 0.0
        market_intel = contextual_data.get('market_intel_weight', 0.0) if contextual_data else 0.0
        market_signal = contextual_data.get('market_signal') if contextual_data else None

        # Calculate projected final score using Phase 3.2 blending
        projected_final = self._calculate_projected_final(
            current_score, over_under, progress,
            ml_weight=ml_weight,
            market_intel=market_intel,
            market_signal=market_signal
        )

        # Apply contextual adjustments to projection
        if contextual_data:
            projected_final = self._apply_contextual_adjustments(
                projected_final, progress, contextual_data
            )

        # Calculate realistic variance using square root decay
        current_std = self._calculate_variance(progress)

        # Apply contextual adjustments to variance
        if contextual_data:
            current_std = self._adjust_variance_contextually(
                current_std, contextual_data
            )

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

        # Determine confidence level based on both progress AND probability certainty
        probability_max = max(over_prob, under_prob)
        confidence_level = self._determine_confidence_level(progress, probability_max)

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
                                   over_under: float, progress: float,
                                   ml_weight: float = 0.0,
                                   market_intel: float = 0.0,
                                   ml_prediction: Optional[float] = None,
                                   market_signal: Optional[float] = None) -> float:
        """
        Calculate projected final score using Phase 3.2 blending formula

        Phase 3.2 formula:
        final_projection = (
            ml_weight * ml_prediction +
            (1 - ml_weight) * (
                market_intel * ou_line +
                (1 - market_intel) * observed_pace
            )
        )

        Args:
            current_score (int): Current score
            over_under (float): O/U line
            progress (float): Game progress (0-1)
            ml_weight (float): Weight for ML prediction (0-1), default 0
            market_intel (float): Weight for market O/U line (0-1), default 0
            ml_prediction (Optional[float]): ML model prediction
            market_signal (Optional[float]): Market signal adjustment

        Returns:
            float: Projected final score
        """
        # Prevent division by zero
        if progress < 0.01:
            # Early game: use O/U line with market adjustment
            base_projection = over_under
            if market_signal is not None:
                # Phase 3.1: weight_market = 0.5 + 0.3 * market_signal
                weight_market = 0.5 + 0.3 * market_signal
                # Apply market weight to O/U line adjustment
                market_adjustment = (weight_market - 0.5) * over_under * 0.1
                base_projection += market_adjustment
            return base_projection

        # Calculate observed pace (actual scoring rate)
        observed_pace = current_score / progress

        # If no ML/market weights provided, use traditional blending
        if ml_weight == 0.0 and market_intel == 0.0:
            # Traditional weighted blending: early game relies more on O/U, late game on pace
            # Use progress^2 to make the transition smoother
            weight_observed = progress ** 2
            weight_ou = 1 - weight_observed
            projected = (weight_observed * observed_pace) + (weight_ou * over_under)
            return projected

        # Phase 3.2: Advanced blending with ML and Market Intel

        # Generate ML prediction if not provided (placeholder model)
        if ml_prediction is None:
            ml_prediction = self._generate_ml_prediction(
                current_score, over_under, progress, observed_pace
            )

        # Apply market signal to O/U line if provided
        adjusted_ou_line = over_under
        if market_signal is not None:
            # Phase 3.1: weight_market = 0.5 + 0.3 * market_signal
            weight_market = 0.5 + 0.3 * market_signal
            # Adjust O/U line based on market weight
            market_adjustment = (weight_market - 0.5) * over_under * 0.05
            adjusted_ou_line = over_under + market_adjustment
            logger.debug(f"Market weight: {weight_market:.3f}, O/U adjustment: {market_adjustment:.2f}")

        # Phase 3.2 formula implementation
        market_pace_blend = (market_intel * adjusted_ou_line) + ((1 - market_intel) * observed_pace)
        final_projection = (ml_weight * ml_prediction) + ((1 - ml_weight) * market_pace_blend)

        logger.debug(
            f"Phase 3.2 blending: ML={ml_prediction:.1f}@{ml_weight:.2f}, "
            f"Market={adjusted_ou_line:.1f}@{market_intel:.2f}, "
            f"Pace={observed_pace:.1f}, Final={final_projection:.1f}"
        )

        return final_projection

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

    def _determine_confidence_level(self, progress: float, probability_max: float = None) -> str:
        """
        Determine confidence level based on game progress AND probability certainty

        Args:
            progress (float): Game progress (0-1)
            probability_max (float): Highest probability (0-100), if available

        Returns:
            str: Confidence level description
        """
        # If probability is very certain (near 100%), confidence is high regardless of time
        if probability_max is not None:
            if probability_max >= 99:
                return 'certain'
            elif probability_max >= 90:
                return 'very high'
            elif probability_max >= 75:
                return 'high'
            elif probability_max >= 60:
                return 'medium'
            elif probability_max <= 55:  # Very close to 50/50
                return 'very low'

        # Otherwise base on game progress (time elapsed)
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

    def _apply_contextual_adjustments(
        self,
        projected_final: float,
        progress: float,
        contextual_data: Dict
    ) -> float:
        """
        Apply contextual adjustments to projected final score

        Args:
            projected_final (float): Base projected final
            progress (float): Game progress (0-1)
            contextual_data (Dict): Contextual metrics

        Returns:
            float: Adjusted projected final
        """
        mean_adjustment = 0.0
        remaining_time_factor = 1 - progress

        # NBA adjustments - NOTE: NBA foul pace affects variance, not mean (see variance method)
        if 'nba_pace' in contextual_data and contextual_data['nba_pace'] is not None:
            # Pace: 98 = league average
            # Higher pace = more possessions = more points
            pace = contextual_data['nba_pace']
            pace_adjustment = (pace - 98) * 0.3 * remaining_time_factor
            mean_adjustment += pace_adjustment
            logger.debug(f"NBA Pace adjustment: {pace_adjustment:.2f}")

        # NFL adjustments - Phase 3 formula: mean += penalty_yards * 0.05
        if 'nfl_penalty_yards' in contextual_data and contextual_data['nfl_penalty_yards']:
            penalty_yards = contextual_data['nfl_penalty_yards']
            # Phase 3: penalties ADD points (clock stoppages, extended drives)
            penalty_adjustment = penalty_yards * 0.05 * remaining_time_factor
            mean_adjustment += penalty_adjustment
            logger.debug(f"NFL Penalty adjustment (Phase 3): +{penalty_adjustment:.2f}")

        if 'nfl_turnovers' in contextual_data and contextual_data['nfl_turnovers']:
            # More turnovers = disrupted drives = potentially lower score
            turnovers = contextual_data['nfl_turnovers']
            turnover_adjustment = -turnovers * 2.5 * remaining_time_factor
            mean_adjustment += turnover_adjustment
            logger.debug(f"NFL Turnover adjustment: {turnover_adjustment:.2f}")

        # MLB adjustments - Phase 3 formula: mean -= tiredness * 2 (late innings)
        if 'mlb_pitcher_tiredness' in contextual_data and contextual_data['mlb_pitcher_tiredness'] is not None:
            tiredness = contextual_data['mlb_pitcher_tiredness']
            # Late innings: stronger effect when progress > 0.7 (innings 7-9)
            if progress > 0.7:
                # Phase 3: SUBTRACT from mean (tired pitcher = FEWER runs for that team)
                pitcher_adjustment = -tiredness * 2.0 * remaining_time_factor
                logger.debug(f"MLB Pitcher adjustment (Phase 3, late innings): {pitcher_adjustment:.2f}")
            else:
                # Early/mid game: minimal effect
                pitcher_adjustment = -tiredness * 0.5 * remaining_time_factor
                logger.debug(f"MLB Pitcher adjustment (early/mid): {pitcher_adjustment:.2f}")
            mean_adjustment += pitcher_adjustment

        # NHL adjustments - NOTE: NHL PP affects variance (see variance method)
        if 'nhl_pp_minutes' in contextual_data and contextual_data['nhl_pp_minutes']:
            # Power-play minutes = more scoring opportunities (mean adjustment)
            pp_minutes = contextual_data['nhl_pp_minutes']
            pp_adjustment = pp_minutes * 0.5 * remaining_time_factor
            mean_adjustment += pp_adjustment
            logger.debug(f"NHL PP mean adjustment: {pp_adjustment:.2f}")

        # Market signal - handled separately in projection blending (Phase 3.2)
        # Not applied as direct mean adjustment

        adjusted_final = projected_final + mean_adjustment
        logger.info(f"Phase 3 mean adjustments: {mean_adjustment:.2f} (final: {adjusted_final:.2f})")

        return adjusted_final

    def _adjust_variance_contextually(
        self,
        base_std: float,
        contextual_data: Dict
    ) -> float:
        """
        Adjust variance based on contextual factors (Phase 3 formulas)

        Args:
            base_std (float): Base standard deviation
            contextual_data (Dict): Contextual metrics

        Returns:
            float: Adjusted standard deviation
        """
        variance_multiplier = 1.0

        # NBA - Phase 3 formula: variance *= (1 + 0.1 * foul_pace)
        if 'nba_foul_pace' in contextual_data and contextual_data['nba_foul_pace'] is not None:
            foul_pace = contextual_data['nba_foul_pace']
            # Phase 3: variance increases with foul pace
            foul_variance_mult = 1 + 0.1 * foul_pace
            variance_multiplier *= foul_variance_mult
            logger.debug(f"NBA Foul Pace variance mult (Phase 3): {foul_variance_mult:.3f}")

        # NFL: Turnovers increase variance
        if 'nfl_turnovers' in contextual_data and contextual_data['nfl_turnovers']:
            if contextual_data['nfl_turnovers'] > 4:
                variance_multiplier *= 1.25  # High variance game

        # NHL - Phase 3 formula: variance *= (1 + 0.15 * pp_minutes/10)
        if 'nhl_pp_minutes' in contextual_data and contextual_data['nhl_pp_minutes']:
            pp_minutes = contextual_data['nhl_pp_minutes']
            # Phase 3: variance increases with power-play minutes
            pp_variance_mult = 1 + 0.15 * (pp_minutes / 10)
            variance_multiplier *= pp_variance_mult
            logger.debug(f"NHL PP variance mult (Phase 3): {pp_variance_mult:.3f}")

        # Market signal reduces variance (sharps have info)
        if 'market_signal' in contextual_data and contextual_data['market_signal'] is not None:
            signal_strength = abs(contextual_data['market_signal'])
            if signal_strength > 0.7:
                variance_multiplier *= 0.9  # More confident with strong signal

        adjusted_std = base_std * variance_multiplier
        logger.debug(f"Phase 3 variance multiplier: {variance_multiplier:.3f}, adjusted std: {adjusted_std:.2f}")

        return max(adjusted_std, 0.1)  # Minimum std of 0.1

    def _generate_ml_prediction(
        self,
        current_score: int,
        over_under: float,
        progress: float,
        observed_pace: float
    ) -> float:
        """
        Generate ML model prediction (placeholder implementation)

        This is a simple heuristic model. In production, this would be replaced
        with a trained ML model (Random Forest, XGBoost, Neural Network, etc.)

        Args:
            current_score (int): Current score
            over_under (float): O/U line
            progress (float): Game progress
            observed_pace: Current scoring pace

        Returns:
            float: ML prediction for final score
        """
        # Placeholder: Use a weighted combination of observed pace and O/U
        # with adjustments based on progress

        # Early game: trust O/U more
        # Late game: trust observed pace more
        # Middle game: blend with slight bias toward historical patterns

        if progress < 0.25:
            # Early: 70% O/U, 30% pace
            ml_pred = 0.7 * over_under + 0.3 * observed_pace
        elif progress < 0.75:
            # Mid: 40% O/U, 60% pace with regression toward mean
            pace_component = observed_pace * 0.9 + over_under * 0.1  # Slight regression
            ml_pred = 0.4 * over_under + 0.6 * pace_component
        else:
            # Late: 90% pace, 10% O/U
            ml_pred = 0.9 * observed_pace + 0.1 * over_under

        logger.debug(f"ML prediction (placeholder): {ml_pred:.2f}")
        return ml_pred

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
