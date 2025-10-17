#!/usr/bin/env python3
"""
Test Script for Enhanced Simulation Features
Verifies all improvements work correctly
"""

import sys
import os
sys.path.insert(0, 'src')

from sport_config import get_sport_config, TimeParser, SPORT_CONFIGS
from simulation import OverUnderSimulator
import numpy as np

# Color codes
GREEN = '\033[92m'
RED = '\033[91m'
BLUE = '\033[94m'
YELLOW = '\033[93m'
RESET = '\033[0m'


def print_test(test_name, passed):
    """Print test result"""
    status = f"{GREEN}✓ PASS{RESET}" if passed else f"{RED}✗ FAIL{RESET}"
    print(f"  {status} - {test_name}")
    return passed


def test_sport_configurations():
    """Test sport configuration loading"""
    print(f"\n{BLUE}Testing Sport Configurations...{RESET}")

    tests_passed = 0
    total_tests = 0

    # Test all sports load
    for sport_name in ['NFL', 'NBA', 'NHL', 'MLB']:
        total_tests += 1
        try:
            config = get_sport_config(sport_name)
            tests_passed += print_test(f"{sport_name} config loads", True)
        except Exception as e:
            print_test(f"{sport_name} config loads", False)
            print(f"    Error: {e}")

    # Test NFL specifics
    total_tests += 1
    nfl_config = get_sport_config('NFL')
    tests_passed += print_test(
        "NFL has 4 quarters of 15 min",
        nfl_config.total_periods == 4 and nfl_config.minutes_per_period == 15.0
    )

    # Test NBA specifics
    total_tests += 1
    nba_config = get_sport_config('NBA')
    tests_passed += print_test(
        "NBA has 4 quarters of 12 min",
        nba_config.total_periods == 4 and nba_config.minutes_per_period == 12.0
    )

    # Test MLB (innings-based)
    total_tests += 1
    mlb_config = get_sport_config('MLB')
    tests_passed += print_test(
        "MLB is innings-based (not time-based)",
        not mlb_config.time_based and mlb_config.total_periods == 9
    )

    return tests_passed, total_tests


def test_time_parsing():
    """Test time parsing functionality"""
    print(f"\n{BLUE}Testing Time Parsing...{RESET}")

    tests_passed = 0
    total_tests = 0

    nfl_parser = TimeParser(get_sport_config('NFL'))

    # Test standard time format
    test_cases = [
        ("10:00", 600, "Parse 10:00 as 600 seconds"),
        ("5:30", 330, "Parse 5:30 as 330 seconds"),
        ("0:00", 0, "Parse 0:00 as 0 seconds"),
        ("15:00", 900, "Parse 15:00 as 900 seconds"),
    ]

    for time_str, expected, description in test_cases:
        total_tests += 1
        result = nfl_parser.parse_time_remaining(time_str)
        tests_passed += print_test(description, result == expected)

    # Test special states
    total_tests += 1
    tests_passed += print_test(
        "Parse 'End' as 0 seconds",
        nfl_parser.parse_time_remaining("End") == 0
    )

    total_tests += 1
    tests_passed += print_test(
        "Parse 'Final' as 0 seconds",
        nfl_parser.parse_time_remaining("Final") == 0
    )

    return tests_passed, total_tests


def test_progress_calculation():
    """Test game progress calculation"""
    print(f"\n{BLUE}Testing Progress Calculation...{RESET}")

    tests_passed = 0
    total_tests = 0

    nfl_parser = TimeParser(get_sport_config('NFL'))

    # Test various game states
    test_cases = [
        (1, "15:00", 0.0, "Start of Q1"),
        (1, "0:00", 0.25, "End of Q1"),
        (2, "15:00", 0.25, "Start of Q2"),
        (3, "7:30", 0.5625, "Mid Q3"),  # 50% + half of 12.5%
        (4, "0:00", 1.0, "End of Q4"),
    ]

    for period, time, expected, description in test_cases:
        total_tests += 1
        result = nfl_parser.calculate_progress(period, time)
        # Allow small floating point differences
        passed = abs(result - expected) < 0.01
        tests_passed += print_test(f"{description} = {expected:.1%}", passed)
        if not passed:
            print(f"      Got: {result:.1%}, Expected: {expected:.1%}")

    return tests_passed, total_tests


def test_simulator_states():
    """Test simulator game state handling"""
    print(f"\n{BLUE}Testing Simulator Game States...{RESET}")

    tests_passed = 0
    total_tests = 0

    sim = OverUnderSimulator(sport='NFL')

    # Test pre-game state
    total_tests += 1
    result = sim.calculate_probability(
        current_score=0,
        over_under=45.5,
        status='Scheduled',
        period=None,
        time_remaining=None
    )
    tests_passed += print_test(
        "Pre-game returns 50/50 probabilities",
        result['game_state'] == 'pre-game' and
        result['over_probability_pct'] == 50.0 and
        result['under_probability_pct'] == 50.0
    )

    # Test final game state
    total_tests += 1
    result = sim.calculate_probability(
        current_score=52,
        over_under=45.5,
        status='Final',
        period=4,
        time_remaining='0:00'
    )
    tests_passed += print_test(
        "Final game with score > O/U returns 100% over",
        result['game_state'] == 'final' and
        result['over_probability_pct'] == 100.0
    )

    # Test final with under
    total_tests += 1
    result = sim.calculate_probability(
        current_score=38,
        over_under=45.5,
        status='Final',
        period=4,
        time_remaining='0:00'
    )
    tests_passed += print_test(
        "Final game with score < O/U returns 100% under",
        result['game_state'] == 'final' and
        result['under_probability_pct'] == 100.0
    )

    # Test push
    total_tests += 1
    result = sim.calculate_probability(
        current_score=45,
        over_under=45.0,
        status='Final',
        period=4,
        time_remaining='0:00'
    )
    tests_passed += print_test(
        "Final game with exact push returns 50/50",
        result['result'] == 'push' and
        result['over_probability_pct'] == 50.0
    )

    return tests_passed, total_tests


def test_weighted_blending():
    """Test weighted blending prevents wild early projections"""
    print(f"\n{BLUE}Testing Weighted Blending...{RESET}")

    tests_passed = 0
    total_tests = 0

    sim = OverUnderSimulator(sport='NFL')

    # Early game: should rely more on O/U line
    total_tests += 1
    result_early = sim.calculate_probability(
        current_score=14,  # High scoring early
        over_under=45.0,
        status='InProgress',
        period=1,
        time_remaining='10:00'
    )
    # Projected should be closer to 45 than to naive 14/0.08 = 175
    tests_passed += print_test(
        "Early game doesn't project wildly high",
        30 < result_early['projected_final'] < 70  # Reasonable range
    )

    # Late game: should rely more on observed pace
    total_tests += 1
    result_late = sim.calculate_probability(
        current_score=42,
        over_under=45.0,
        status='InProgress',
        period=4,
        time_remaining='2:00'
    )
    # Progress ~= 95%, so projection should be close to 42/(0.95) = 44.2
    tests_passed += print_test(
        "Late game uses observed pace",
        42 < result_late['projected_final'] < 48
    )

    return tests_passed, total_tests


def test_confidence_intervals():
    """Test confidence interval calculations"""
    print(f"\n{BLUE}Testing Confidence Intervals...{RESET}")

    tests_passed = 0
    total_tests = 0

    sim = OverUnderSimulator(sport='NFL')

    # Test that confidence intervals exist
    total_tests += 1
    result = sim.calculate_probability(
        current_score=28,
        over_under=45.0,
        status='InProgress',
        period=3,
        time_remaining='5:00'
    )
    tests_passed += print_test(
        "Confidence intervals are calculated",
        'confidence_interval_5' in result and 'confidence_interval_95' in result
    )

    # Test CI ordering
    total_tests += 1
    ci_5 = result['confidence_interval_5']
    ci_95 = result['confidence_interval_95']
    tests_passed += print_test(
        "CI_5 < projected < CI_95",
        ci_5 < result['projected_final'] < ci_95
    )

    # Test CI width decreases with progress
    total_tests += 1
    result_early = sim.calculate_probability(
        current_score=7, over_under=45.0, status='InProgress',
        period=1, time_remaining='10:00'
    )
    result_late = sim.calculate_probability(
        current_score=40, over_under=45.0, status='InProgress',
        period=4, time_remaining='2:00'
    )
    early_width = result_early['confidence_interval_95'] - result_early['confidence_interval_5']
    late_width = result_late['confidence_interval_95'] - result_late['confidence_interval_5']
    tests_passed += print_test(
        "CI narrows as game progresses",
        late_width < early_width
    )

    return tests_passed, total_tests


def test_reproducibility():
    """Test random seed reproducibility"""
    print(f"\n{BLUE}Testing Reproducibility...{RESET}")

    tests_passed = 0
    total_tests = 0

    sim = OverUnderSimulator(sport='NFL')

    # Run simulation twice with same seed
    total_tests += 1
    result1 = sim.calculate_probability(
        current_score=28, over_under=45.0, status='InProgress',
        period=2, time_remaining='8:00', random_seed=42
    )
    result2 = sim.calculate_probability(
        current_score=28, over_under=45.0, status='InProgress',
        period=2, time_remaining='8:00', random_seed=42
    )
    tests_passed += print_test(
        "Same seed produces identical results",
        result1['over_probability_pct'] == result2['over_probability_pct']
    )

    # Run without seed (should be random)
    total_tests += 1
    result3 = sim.calculate_probability(
        current_score=28, over_under=45.0, status='InProgress',
        period=2, time_remaining='8:00'
    )
    # Should work without error (might be same by chance, but that's ok)
    tests_passed += print_test(
        "No seed works correctly",
        'over_probability_pct' in result3
    )

    return tests_passed, total_tests


def test_push_handling():
    """Test push prevention"""
    print(f"\n{BLUE}Testing Push Prevention...{RESET}")

    tests_passed = 0
    total_tests = 0

    sim = OverUnderSimulator(sport='NFL')

    # Test with whole number O/U (should adjust internally)
    total_tests += 1
    result = sim.calculate_probability(
        current_score=30, over_under=45.0, status='InProgress',
        period=3, time_remaining='10:00', random_seed=42
    )
    # Push probability should be very low (not exactly 0 due to simulation variance)
    tests_passed += print_test(
        "Whole number O/U has low push probability",
        result.get('push_probability_pct', 0) < 1.0
    )

    return tests_passed, total_tests


def test_error_handling():
    """Test error handling and fallbacks"""
    print(f"\n{BLUE}Testing Error Handling...{RESET}")

    tests_passed = 0
    total_tests = 0

    sim = OverUnderSimulator(sport='NFL')

    # Test with missing data
    total_tests += 1
    try:
        result = sim.calculate_probability(
            current_score=20,
            over_under=45.0,
            status=None,
            period=None,
            time_remaining=None
        )
        tests_passed += print_test(
            "Handles missing period/time gracefully",
            'projected_final' in result
        )
    except Exception as e:
        print_test("Handles missing period/time gracefully", False)
        print(f"    Error: {e}")

    # Test with invalid values
    total_tests += 1
    try:
        result = sim.calculate_probability(
            current_score=0,
            over_under=0,  # Invalid O/U
            status='InProgress',
            period=2,
            time_remaining='10:00'
        )
        tests_passed += print_test(
            "Handles O/U=0 gracefully",
            result is not None
        )
    except Exception:
        print_test("Handles O/U=0 gracefully", False)

    return tests_passed, total_tests


def main():
    """Run all tests"""
    print("=" * 60)
    print("  Enhanced Simulation Testing Suite")
    print("=" * 60)

    all_tests_passed = 0
    all_total_tests = 0

    test_functions = [
        test_sport_configurations,
        test_time_parsing,
        test_progress_calculation,
        test_simulator_states,
        test_weighted_blending,
        test_confidence_intervals,
        test_reproducibility,
        test_push_handling,
        test_error_handling,
    ]

    for test_func in test_functions:
        passed, total = test_func()
        all_tests_passed += passed
        all_total_tests += total

    # Summary
    print("\n" + "=" * 60)
    print(f"{BLUE}Test Summary{RESET}")
    print("=" * 60)

    pass_rate = (all_tests_passed / all_total_tests * 100) if all_total_tests > 0 else 0

    print(f"\nTotal Tests: {all_total_tests}")
    print(f"Passed: {GREEN}{all_tests_passed}{RESET}")
    print(f"Failed: {RED}{all_total_tests - all_tests_passed}{RESET}")
    print(f"Pass Rate: {pass_rate:.1f}%\n")

    if all_tests_passed == all_total_tests:
        print(f"{GREEN}✓ All tests passed!{RESET}")
        print(f"\n{BLUE}Enhancements are working correctly.{RESET}\n")
        return 0
    else:
        print(f"{RED}✗ Some tests failed.{RESET}")
        print(f"\n{YELLOW}Please review the failures above.{RESET}\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())
