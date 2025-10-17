# Quick Start Guide

Get up and running with the Sports Forecast App in 3 minutes!

## Prerequisites Check

```bash
# Check Python version (need 3.8+)
python3 --version

# Should show: Python 3.12.7 or higher
```

## Installation (First Time Only)

### Step 1: Navigate to Project
```bash
cd "/Users/frank/Desktop/Sports Project"
```

### Step 2: Verify Your Setup
Your `.env` file is already configured with your API key. You're ready to go!

### Step 3: Run the App

**Option A - Using the run script (recommended):**
```bash
./run.sh
```

**Option B - Manual activation:**
```bash
source venv/bin/activate
python main.py
```

## Using the App

### First Launch

1. The app window will open
2. Click **"Fetch Live Data"** button
3. Games will appear in the left panel

### If No Games Show

This is normal! It means:
- No NFL games are currently scheduled
- It's off-season
- Games haven't started yet

Check the [NFL Schedule](https://www.nfl.com/schedules/) for game times.

### During Game Days

1. **Click "Fetch Live Data"** to load current games
2. **Select a game** from the list (click on it)
3. **View details** in the right panel:
   - Current score
   - Game status and time
   - Stadium information
   - Over/Under line

4. **See the forecast** in the bottom charts:
   - **Left chart**: Probability bars (Over vs Under)
   - **Right chart**: Score distribution with projections

5. **Enable Auto-Refresh** checkbox to update every 60 seconds

## Testing the API Connection

To verify your API is working, run this quick test:

```bash
source venv/bin/activate
python -c "
from dotenv import load_dotenv
import os
load_dotenv()
from src.api_client import SportsDataAPI
api = SportsDataAPI(os.getenv('SPORTSDATA_API_KEY'))
print('API Key loaded:', '✓' if api.api_key else '✗')
season = api.get_current_season()
print(f'Current NFL Season: {season}')
week = api.get_current_week()
print(f'Current Week: {week}')
print('API connection successful!')
"
```

## Common Issues

### "No module named 'requests'"
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "API key not found"
Check that `.env` file exists and contains:
```
SPORTSDATA_API_KEY=f42991bd88e346b79ce40cc8612f8b00
```

### Window doesn't appear
Try using `pythonw` instead:
```bash
pythonw main.py
```

## Understanding the Forecast

### Over/Under Basics
- **Over/Under Line**: The total points betting line (e.g., 45.5)
- **Current Total**: Sum of both teams' current scores
- **Projected Final**: Estimated final total based on game progress

### Probability Calculation
The app uses Monte Carlo simulation (10,000 runs) considering:
- Current score
- Time remaining
- Historical scoring patterns
- Game uncertainty

### Chart Interpretation

**Probability Bars:**
- Green bar is taller = Over is more likely
- Red bar is taller = Under is more likely
- Percentage shown on each bar

**Score Distribution:**
- Bell curve shows possible final scores
- Red dashed line = Over/Under betting line
- Green line = Current score
- Orange line = Projected final total
- Area under curve = probability

## Next Steps

### Milestone 1 Complete! ✓

You now have:
- ✓ Working Tkinter GUI
- ✓ Live NFL data connection
- ✓ Over/Under probability forecasts
- ✓ Interactive charts
- ✓ Auto-refresh functionality

### Future Enhancements

See [README.md](README.md) for the full roadmap including:
- More sports (NBA, MLB, NHL)
- Advanced statistical models
- Historical data analysis
- Database integration

## Support

**For API Issues:**
- Check [SportsData.io Documentation](https://sportsdata.io/developers/api-documentation/nfl)
- Verify your API key at [SportsData.io Dashboard](https://sportsdata.io/my-account)

**For App Issues:**
- Check console output for error messages
- Verify all dependencies installed: `pip list`
- Ensure virtual environment is activated

## Tips

1. **During live games**, enable auto-refresh for real-time updates
2. **Compare multiple games** by selecting different games from the list
3. **Watch probability shifts** as games progress and scoring changes
4. **Best time to use**: Sunday afternoons during NFL season (Sep-Jan)

---

**Ready to forecast!** 🏈📊

Happy sports forecasting! If you have any questions, refer to the full [README.md](README.md).
