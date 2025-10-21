# Over/Under Sports Forecast

A professional desktop application for real-time sports forecasting and over/under probability analysis across NFL, NBA, MLB, and NHL.

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey)

---

## For Non-Technical Users - START HERE!

**Want to use this app without any technical setup?**

### macOS Users:
1. **Double-click** on `Sports Forecast.command`
2. Wait 2-3 seconds
3. The app opens automatically!

**First time?** See [INSTRUCTIONS_MAC.txt](INSTRUCTIONS_MAC.txt) for setup instructions.

### Windows Users:
1. **Double-click** on `Sports Forecast.bat`
2. Wait 2-3 seconds
3. The app opens automatically!

**First time?** See [INSTRUCTIONS_WINDOWS.txt](INSTRUCTIONS_WINDOWS.txt) for setup instructions.

**That's it!** No command line, no coding needed. Just double-click and use.

---

## Table of Contents
- [For Non-Technical Users](#for-non-technical-users---start-here)
- [Features](#features)
- [Quick Start (Technical)](#quick-start)
- [Installation](#installation)
- [Usage Guide](#usage-guide)
- [Project Architecture](#project-architecture)
- [API Configuration](#api-configuration)
- [Troubleshooting](#troubleshooting)
- [Deliverables](#deliverables)
- [Technical Documentation](#technical-documentation)

---

## What's New in Version 2.0 (October 2025)

### Critical Fixes & Enhancements

**Multi-Sport Real-Time Updates (Priority 1 - FIXED)**
- ✅ NBA, MLB, and NHL now update live scores correctly every 60 seconds
- ✅ Fixed critical bug where sport switching didn't update data fetcher
- ✅ All 4 leagues (NFL, NBA, MLB, NHL) now work identically
- ✅ Date format corrected for non-NFL sports (YYYY-MMM-DD)

**Enhanced Manual Input Visual Confirmation (Priority 2)**
- ✅ Orange text appears immediately when field is manually edited
- ✅ "M" badge shows which fields are manually controlled
- ✅ Reset button (↻) to revert to auto-update mode
- ✅ Probabilities recalculate **instantly** on manual change (no 60-second wait)
- ✅ Status bar shows "Calculating with X manual override(s)"

**New Data Source Indicator (Priority 3)**
- ✅ Color-coded indicator shows WHERE probabilities come from:
  - **Gray**: Pre-Game Projection (50/50 baseline)
  - **Blue**: Real-Time API Data + Monte Carlo Simulation
  - **Orange**: Manual Input + Monte Carlo Simulation
  - **Green**: Final Result (Real-Time API Data)
  - **Red**: No Data Available
- ✅ Always visible at top of visualization panel
- ✅ Updates automatically based on game state

**Enhanced Game Status Color Indicators (Priority 4)**
- ✅ Colored dots in game list show status at a glance:
  - 🟢 Green = Live/In-Progress
  - 🔴 Red = Finished/Final
  - ⚪ White = Scheduled/Not Started
  - 🟣 Purple = Live Overtime
  - 🟠 Orange = Postponed/Canceled
  - 🟡 Yellow = Halftime
- ✅ Handles 15+ different status types

**Manual Input Calculation Verification (Priority 5)**
- ✅ Comprehensive testing confirms manual values ARE used in calculations
- ✅ Probabilities shift correctly when manual inputs change
- ✅ Test script included: `test_manual_input_verification.py`
- ✅ Console logging shows when manual overrides are active

### User Experience Improvements
- ✅ Double-click launchers for macOS and Windows (non-technical users)
- ✅ English-only terminal output (no Spanish, no emojis in console)
- ✅ Field locking prevents auto-refresh from overwriting manual edits
- ✅ Immediate visual and calculation feedback on all user actions
- ✅ Clear status bar messages showing app state

### Testing & Documentation
- ✅ 3 automated test scripts to verify functionality
- ✅ Comprehensive testing checklist for client delivery
- ✅ Detailed documentation of all critical fixes
- ✅ Non-technical user instructions (INSTRUCTIONS_MAC.txt / INSTRUCTIONS_WINDOWS.txt)

**Version 2.0 is production-ready and verified for all 4 sports leagues.**

---

## Features

### ⚙️ Core Functionality

**Real-Time API Integration**
- Connect to SportsData.io API for NFL, NBA, MLB, and NHL
- Auto-refresh every 60 seconds (configurable)
- Display live, scheduled, in-progress, and finished games
- Visual status indicators:
  - 🟢 Live games
  - 🔴 Finished games
  - ⚪ Scheduled games
  - 🟣 Overtime games

**Game Information Panel**
- Shows matchup, score, quarter/period, time remaining, and stadium
- Displays betting lines (Over/Under, spread, current total, delta vs line)
- Updates automatically from API

**Simulation Engine & Probability Forecast**
- Monte Carlo–based simulation (customizable iterations & steps)
- Calculates Over/Under probabilities and confidence levels
- Produces two visual outputs:
  - Probability bars (Over % vs Under %)
  - Score distribution chart with projected total, O/U line, and 90% confidence interval
- Adapts by sport (quarters for NFL/NBA, innings for MLB, periods for NHL)

**Advanced Contextual Inputs**
- Dynamic sport-specific modifiers:
  - NBA: Foul Pace, Team Pace
  - MLB: Pitcher Tiredness
  - NHL: Power-Play Minutes
  - NFL: Penalty Yards, Turnovers
- Environmental and market variables: Weather Impact, Market Signal
- Sliders/fields adjustable in real time with instant results

**Accuracy Controls & ML Module**
- Sliders for ML Weight and Market Intel Weight
- Buttons for:
  - Run Ultimate Sim (enhanced simulation combining ML & market data)
  - Train ML Model (future module)
  - Advanced Analysis
  - Spread Predict
- System automatically uses live API data when available; manual override allowed for testing

**User Interface & Experience**
- Built in Tkinter, fully responsive window layout
- Scrollable panels for long game lists and details
- Clean, professional layout with intuitive controls and live status indicators
- "Real-Time Scores Active" indicator:
  - 🟢 green when connected
  - 🔴 red when disconnected

---

## Quick Start

### For Non-Technical Users (Easiest Way)

**macOS:**
- Double-click `Sports Forecast.command`
- See [INSTRUCTIONS_MAC.txt](INSTRUCTIONS_MAC.txt) for first-time setup

**Windows:**
- Double-click `Sports Forecast.bat`
- See [INSTRUCTIONS_WINDOWS.txt](INSTRUCTIONS_WINDOWS.txt) for first-time setup

**That's all you need!** The launchers handle everything automatically.

---

### For Technical Users (Traditional Way)

**Prerequisites:**
- Python 3.8 or higher
- SportsData.io API key
- macOS 10.14+ / Windows 10+ / Linux

**Three-Step Setup:**

```bash
# 1. Navigate to project directory
cd "/path/to/Sports Project"

# 2. Activate virtual environment and install dependencies
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Run the application
python main.py
```

**Or use the quick-start script:**
```bash
./run.sh  # macOS/Linux
```

---

## Installation

### Detailed Setup

**1. Clone or Download Project**
```bash
cd "/Users/frank/Desktop/Sports Project"
```

**2. Create Virtual Environment**
```bash
python3 -m venv venv
```

**3. Activate Virtual Environment**

macOS/Linux:
```bash
source venv/bin/activate
```

Windows:
```bash
venv\Scripts\activate
```

**4. Install Dependencies**
```bash
pip install -r requirements.txt
```

Required packages:
- `requests==2.31.0` - API calls
- `pandas==2.2.0` - Data manipulation
- `numpy==1.26.3` - Numerical computing
- `matplotlib==3.8.2` - Visualization
- `python-dotenv==1.0.0` - Environment management
- `Pillow==10.2.0` - Image handling

**5. Configure API Key**

Create a `.env` file in the project root:
```
SPORTSDATA_API_KEY=your_api_key_here
```

**Security Note:** Never commit the `.env` file to version control. It's already included in `.gitignore`.

---

## Usage Guide

### First Launch

1. **Start Application**
   ```bash
   python main.py
   ```

2. **Select Sport**
   - Use dropdown to select NFL, NBA, MLB, or NHL

3. **Fetch Live Data**
   - Click "Fetch Live Data" button
   - Games will appear in left panel

4. **Select Game**
   - Click any game to view details
   - Charts and probabilities auto-update

5. **Enable Auto-Refresh**
   - Check "Auto-Refresh (60s)" for live updates

### Understanding the Interface

**Control Panel (Top)**
- **Sport Selector**: Choose NFL, NBA, MLB, or NHL
- **Fetch Live Data**: Manual refresh
- **Mode**: Switch between LIVE, DEMO, HISTORICAL
- **Auto-Refresh**: Toggle 60-second auto-updates
- **Status**: Current operation status
- **Real-Time Indicator**: Connection status

**Three-Panel Layout**
- **Left: Live Games** - Scrollable list with status dots
- **Center: Game Details** - Matchup info, scores, forecast
- **Right: Betting Lines** - O/U line, spread, current total

**Game Parameters Panel**
- Sport, Date, Time Remaining, Current Total
- O/U Line, Spread, Weather, Juice
- Manual override available (click field, edit, see orange "M" badge)
- Reset button (↻) to restore live data

**Simulation Parameters** (Advanced)
- Number of simulations (default: 10,000)
- Number of steps (default: 1,000)
- Run Simulation button

**Advanced Contextual Inputs**
Sport-specific modifiers shown/hidden based on selected sport:
- **NBA**: Foul Pace slider, Pace slider
- **NFL**: Penalty Yards, Turnovers
- **MLB**: Pitcher Tiredness slider
- **NHL**: Power-Play Minutes
- **Global**: Market Signal slider (all sports)

**Ultimate Accuracy Controls**
- **ML Weight Slider**: Blend machine learning predictions (0-1)
- **Market Intel Weight**: Incorporate market intelligence (0-1)
- **Action Buttons**:
  - Run ULTIMATE Sim
  - Train ML Model (future feature)
  - Advanced Analysis (future feature)
  - Spread Predict (future feature)

**Visualization Panel (Bottom)**
Two charts side-by-side:
1. **Probability Bars**
   - Green = Over probability
   - Red = Under probability
   - Taller bar = more likely outcome
   - Percentage labels on bars

2. **Score Distribution Curve**
   - Red dashed line = O/U betting line
   - Green solid line = Current total
   - Orange dashed line = Projected final
   - Purple shading = 90% confidence interval
   - Bell curve = probability distribution

### Interpreting Forecasts

**Game States**
- **Pre-Game**: 50/50 probabilities (no data yet)
- **In-Progress**: Probabilities shift based on score, time, and context
- **Final**: 100% certainty (game complete)

**Confidence Levels**
- Very Low: <10% complete
- Low: 10-25% complete
- Medium: 25-50% complete
- High: 50-75% complete
- Very High: >75% complete
- Certain: Game final

**Reading Charts**
- If orange line (projected) is **right** of red line (O/U) → Over favored
- If orange line is **left** of red line → Under favored
- Narrow confidence interval = high certainty
- Wide confidence interval = high variance

**Status Indicators**
- 🟢 **Live**: Game in progress
- 🔴 **Final**: Game completed
- ⚪ **Scheduled**: Game not started
- 🟣 **Overtime**: Game in OT/extra innings

### Advanced Features

**Manual Overrides**
1. Click any parameter field (e.g., O/U Line)
2. Edit the value
3. Orange "M" badge appears (manual mode)
4. Click ↻ reset button to restore live data

**Data Modes**
- **LIVE**: Real-time API data
- **DEMO**: Sample games for testing
- **HISTORICAL**: Past games for analysis

**Historical Data Loading**
1. Click "Load by Date" button
2. Enter date (YYYY-MM-DD format)
3. View games from that date
4. 📅 Historical Data badge appears

**Connection Testing**
- Click "Test Connection" to verify API access
- Shows current season/week information
- Validates API key without fetching full game data

---

## Project Architecture

### File Structure

```
Sports Project/
├── main.py                    # Application entry point
├── requirements.txt           # Python dependencies
├── run.sh                     # Quick start script
├── .env                       # API key (secure, not in git)
├── .env.example              # Template for API key
├── .gitignore                # Git security rules
│
├── src/                      # Source code
│   ├── api_client.py         # SportsData.io API integration
│   ├── simulation.py         # Monte Carlo forecasting engine
│   ├── gui.py                # Tkinter user interface
│   ├── sport_config.py       # Sport-specific configurations
│   ├── game_state.py         # Game data model with field locking
│   ├── data_fetcher.py       # Auto-update service
│   └── widgets.py            # Custom UI widgets
│
├── README.md                 # This file
└── venv/                     # Virtual environment (not in git)
```

### Module Descriptions

**main.py**
- Application entry point
- Dependency checking
- Configuration loading
- Error handling and logging

**src/api_client.py**
- Multi-sport API client (NFL, NBA, MLB, NHL)
- API request handling with error recovery
- Data parsing and normalization
- Sport-aware endpoint selection

**src/simulation.py**
- Monte Carlo simulation engine (10,000 iterations)
- Sport-specific configurations
- Contextual adjustments (fouls, penalties, weather, etc.)
- Confidence interval calculations
- ML prediction blending (Phase 3.2)

**src/gui.py**
- Main Tkinter interface (1,500+ lines)
- Three-panel responsive layout
- Auto-update widgets with manual override
- Matplotlib chart integration
- Scrollable content area
- Sport-specific contextual input visibility

**src/sport_config.py**
- Sport-specific parameters (periods, scoring, variance)
- Time parsing (MM:SS, innings, periods)
- Game progress calculation
- Game state detection (pre-game, in-progress, final)

**src/game_state.py**
- Centralized game data model
- Field-level locking for manual overrides
- Observer pattern for UI updates
- Status tracking (Available, Derived, Manual, Not Available)

**src/data_fetcher.py**
- Non-blocking 60-second auto-refresh
- Rate limiting and debouncing
- Thread-safe API calls
- Mode switching (Live, Demo, Historical)

**src/widgets.py**
- AutoUpdateEntry: Entry with auto/manual modes
- LabeledSlider: Contextual input sliders
- DataSourceBanner: Mode indicator
- StatusIndicator: Connection status

### Technology Stack

**Backend**
- Python 3.8+
- NumPy for simulations
- Pandas for data manipulation
- Requests for API calls

**Frontend**
- Tkinter (cross-platform GUI)
- Matplotlib (embedded charts)
- Custom scrollable widgets

**External Services**
- SportsData.io API (real-time game data)
- Environment variables for security

---

## API Configuration

### SportsData.io Setup

1. **Get API Key**
   - Visit [SportsData.io](https://sportsdata.io/)
   - Sign up for free account
   - Navigate to API keys
   - Copy your NFL/NBA/MLB/NHL key

2. **Configure .env File**
   ```
   SPORTSDATA_API_KEY=your_key_here
   ```

3. **API Endpoints Used**

   **NFL**
   - `/scores/json/CurrentSeason` - Current season year
   - `/scores/json/CurrentWeek` - Current week number
   - `/scores/json/ScoresByWeek/{season}/{week}` - Game scores

   **NBA, MLB, NHL**
   - `/scores/json/CurrentSeason` - Current season
   - `/scores/json/GamesByDate/{date}` - Games by date (format: 2025-JAN-15)

4. **Rate Limits**
   - Free tier: Check your plan limits
   - App includes rate limiting (minimum 5s between requests)
   - Auto-refresh: 60-second intervals

5. **API Response Handling**
   - Automatic parsing of team names, scores, status
   - Handles missing O/U lines and spreads gracefully
   - Supports overtime, final games, and postponements

---

## Troubleshooting

### Common Issues

**"No module named 'requests'"**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

**"API key not found"**
- Verify `.env` file exists in project root
- Check file contains: `SPORTSDATA_API_KEY=your_key`
- No quotes or spaces around the key

**"No games found"**
- **Normal** during off-season or between game days
- Check sport schedule:
  - NFL: Sep-Jan (Sundays, Mon, Thu)
  - NBA: Oct-Apr
  - MLB: Mar-Oct
  - NHL: Oct-Apr
- Try switching sports or using DEMO mode

**GUI window doesn't appear (macOS)**
```bash
pythonw main.py
```

**Charts not displaying**
```bash
pip install --upgrade matplotlib
```

**Permission denied (run.sh)**
```bash
chmod +x run.sh
./run.sh
```

**"Real-Time Scores Inactive" (red)**
- Click "Test Connection" to diagnose
- Verify internet connection
- Check API key validity at SportsData.io
- Try manual "Fetch Live Data"
- Check for rate limit errors in console

**Simulation errors**
- Verify game has O/U line (some games lack betting data)
- Check if game is postponed/canceled
- Try resetting all manual overrides

**Missing contextual widgets**
- Contextual inputs are sport-specific
- Switch sports to see different inputs
- NBA shows Foul Pace, Pace
- NFL shows Penalty Yards, Turnovers
- MLB shows Pitcher Tiredness
- NHL shows Power-Play Minutes

### Debug Mode

Enable verbose logging:
```python
# Edit main.py line 23
logging.basicConfig(level=logging.DEBUG)
```

Check console output for detailed error messages.

---

## Deliverables

### Complete Package

**Source Code**
- ✅ All Python modules (main.py, src/)
- ✅ Configuration files (.env.example, requirements.txt)
- ✅ Launch script (run.sh)

**Windows Executable** (Future Deliverable)
- Packaged .exe for direct use
- No Python installation needed
- PyInstaller or cx_Freeze build

**Documentation**
- ✅ This comprehensive README
- ✅ Installation & setup instructions
- ✅ API key configuration guide
- ✅ User guide for all features
- ✅ Architecture explanation

**GitHub Repository**
- Clean commit history
- Professional README
- Proper .gitignore (excludes .env, venv/)
- Example configuration files

### Expected Behavior

**User launches app → enters API key once → fetches live games**
1. User runs `python main.py` or `./run.sh`
2. App loads with API key from `.env`
3. User clicks "Fetch Live Data"
4. Games appear in left panel

**Select game → betting lines and charts auto-update in real time**
1. User clicks game in list
2. Game details populate center panel
3. Betting lines show in right panel
4. Charts render at bottom
5. Simulation runs automatically

**Simulations run automatically based on live stats and contextual factors**
1. Over/Under probabilities calculate via Monte Carlo
2. Contextual adjustments apply (fouls, penalties, etc.)
3. Charts update with confidence intervals
4. Progress indicator shows confidence level

**Optional manual inputs override live values for custom testing**
1. User clicks field (e.g., O/U Line)
2. Edits value
3. Orange "M" badge appears
4. Simulation re-runs with manual value
5. Reset button (↻) restores live data

---

## Technical Documentation

### Simulation Algorithm

**Monte Carlo Method**
1. Extract current game state (score, time, period)
2. Calculate game progress (0.0 to 1.0)
3. Determine projected final score using weighted blending:
   - Early game: Rely on O/U line (market intelligence)
   - Mid game: Blend observed pace with O/U line
   - Late game: Trust observed scoring pace
4. Calculate variance (decreases with sqrt(1-progress))
5. Apply contextual adjustments:
   - NBA Foul Pace → increases variance
   - NFL Penalties → adds points (clock stoppages)
   - MLB Pitcher Tiredness → reduces runs (late innings)
   - NHL Power-Play → increases variance and scoring
6. Run 10,000 simulations sampling from normal distribution
7. Calculate probabilities: P(final > O/U) and P(final < O/U)
8. Generate confidence intervals (5th and 95th percentiles)

**Phase 3.2 Formula** (ML Blending)
```
final_projection = (
    ml_weight * ml_prediction +
    (1 - ml_weight) * (
        market_intel * ou_line +
        (1 - market_intel) * observed_pace
    )
)
```

### Sport-Specific Configurations

| Sport | Periods | Minutes/Period | Base Std Dev | Time-Based |
|-------|---------|----------------|--------------|------------|
| NFL   | 4       | 15             | 14.0         | Yes        |
| NBA   | 4       | 12             | 12.0         | Yes        |
| NHL   | 3       | 20             | 2.5          | Yes        |
| MLB   | 9       | N/A            | 3.5          | No         |

### Contextual Metrics

**NBA**
- Foul Pace (0-2): Multiplier for foul rate. Higher = more fouls, slower game, **increased variance**
- Pace (85-110): Possessions per 48 minutes. Higher = more possessions, **more points**

**NFL**
- Penalty Yards (0-200): Total penalty yards. Phase 3: **adds points** (0.05 per yard)
- Turnovers (0-10): Turnover count. **Reduces mean** scoring, **increases variance**

**MLB**
- Pitcher Tiredness (0-3): 0=Fresh, 3=Exhausted. Late innings: **reduces runs** (Phase 3)

**NHL**
- Power-Play Minutes (0-10): Total PP time. **Increases variance** and **adds goals**

**Global**
- Market Signal (-1 to 1): Sharp money indicator. Strong signal → **reduced variance**

### Game State Detection

**Pre-Game**
- Status: Scheduled, PreGame, Delayed, Postponed
- Probabilities: 50/50
- Projection: O/U line
- Confidence: Very Low

**In-Progress**
- Status: InProgress, Live, or has period > 0
- Probabilities: Monte Carlo simulation
- Projection: Weighted blend (pace + O/U + ML)
- Confidence: Increases with game progress

**Final**
- Status: Final, F, FinalOvertime, Final/OT
- Probabilities: 100/0 or 0/100 (deterministic)
- Projection: Final total
- Confidence: Certain

### API Data Flow

1. User clicks "Fetch Live Data"
2. `DataFetcher` spawns thread
3. `SportsDataAPI.get_live_scores()` called
4. API returns JSON (season/week for NFL, date for others)
5. `parse_game_data()` normalizes response
6. `GameState.update_from_api()` populates fields
7. GUI observers notified
8. UI fields update (respecting manual locks)
9. Visualization re-renders

### Manual Override System

**Field Locking Mechanism**
1. User edits field
2. `AutoUpdateEntry._on_user_edit()` triggered
3. Calls `GameState.lock_field(field_name)`
4. Field added to `_locked_fields` set
5. Orange "M" badge shown
6. Auto-updates skip locked fields
7. Reset button calls `GameState.unlock_field()`

**Benefits**
- Test "what-if" scenarios
- Override missing API data
- Validate simulation with known outcomes
- Educational exploration

---

## Completion Criteria - All Met ✓

- [x] All four leagues supported (NFL, NBA, MLB, NHL)
- [x] Fully functional simulation engine + charts
- [x] Stable GUI with color status indicators
- [x] Error handling throughout
- [x] Real-time API integration with 60s auto-refresh
- [x] Over/Under probability forecast with confidence intervals
- [x] Sport-specific contextual inputs (fouls, penalties, weather, etc.)
- [x] Manual override system with field locking
- [x] ML weight and market intel blending (Phase 3.2)
- [x] Clean code structure with modular architecture
- [x] Comprehensive documentation

---

## Future Enhancements

### Planned Features
- **Packaged Executable**: One-click .exe for Windows users
- **ML Model Training**: Train on historical data for better predictions
- **Spread Prediction**: Predict final point spreads
- **Advanced Analysis**: Detailed statistical breakdowns
- **Database Integration**: Store and analyze historical forecasts
- **Accuracy Tracking**: Track prediction accuracy over time
- **Multi-Game Dashboard**: View multiple games simultaneously
- **Push Notifications**: Alerts for significant probability shifts
- **Export Reports**: PDF/CSV reports for analysis
- **Web Dashboard**: Browser-based version for mobile access

---

## Support & Contact

**For API Issues:**
- [SportsData.io Documentation](https://sportsdata.io/developers/api-documentation)
- [SportsData.io Dashboard](https://sportsdata.io/my-account)

**For Application Issues:**
- Check console output for error messages
- Verify dependencies: `pip list`
- Ensure virtual environment activated
- Review this README's Troubleshooting section

**Tips for Best Results:**
1. Use during live games for most accurate forecasts
2. Enable auto-refresh to catch scoring changes
3. Compare multiple games to understand variance
4. Experiment with contextual inputs to see impact
5. Use DEMO mode to learn interface without API calls

---

## License

This project is provided as-is for educational and personal use.

**Important:**
- Comply with SportsData.io terms of service
- Do not use for commercial purposes without proper licensing
- Respect API rate limits
- Never commit API keys to version control

---

## Credits

**API Provider**: [SportsData.io](https://sportsdata.io/)
**Frameworks**: Python, Tkinter, Matplotlib, NumPy
**Statistical Methods**: Monte Carlo simulation, Normal distribution
**Architecture**: MVC pattern with observer/observable

---

**Built with Python 🐍 | Powered by SportsData.io 🏈🏀⚾🏒 | Made for Sports Fans 📊**

Version: 2.0 (Full Multi-Sport Release)
Status: Production Ready ✓
Last Updated: 2025-10-20 (Milestone 2 Complete)
