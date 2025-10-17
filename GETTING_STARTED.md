# Getting Started - Sports Forecast App

Welcome! This guide will get you up and running in under 5 minutes.

## What You Have

✅ **Fully configured project** - Everything is set up and ready
✅ **API key configured** - Your SportsData.io key is secure in `.env`
✅ **Virtual environment** - Python dependencies installed
✅ **All code complete** - GUI, API client, simulation engine ready
✅ **Documentation** - Comprehensive guides included

## Quick Start (3 Steps)

### Step 1: Open Terminal

```bash
cd "/Users/frank/Desktop/Sports Project"
```

### Step 2: Run Verification (Optional but Recommended)

```bash
./verify_setup.py
```

You should see all green checkmarks ✓

### Step 3: Launch the App

```bash
./run.sh
```

**That's it!** The GUI will open.

## First Use

When the app opens:

1. **Click "Fetch Live Data"** - This loads current NFL games
2. **Select a game** - Click any game in the left panel
3. **View forecast** - See probabilities and charts below

### If No Games Appear

This is **completely normal** if:
- It's NFL off-season (Feb-Aug)
- No games are scheduled today
- Games haven't started yet

Your app is working correctly! Check [NFL Schedule](https://www.nfl.com/schedules/) for game times.

## Features Overview

### Main Interface

```
┌─────────────────────────────────────────────┐
│  [Sport: NFL ▼] [Fetch Data] [Auto-Refresh]│
├──────────────────┬──────────────────────────┤
│  LIVE GAMES      │  GAME DETAILS            │
│  ┌─────────────┐ │  Team vs Team            │
│  │ Game 1      │ │  Score: 21-14            │
│  │ Game 2      │ │  Quarter: Q3             │
│  │ Game 3      │ │  O/U: 45.5               │
│  └─────────────┘ │  Forecast: 55% Over      │
├─────────────────────────────────────────────┤
│  OVER/UNDER PROBABILITY CHARTS              │
│  [Bar Chart]          [Distribution Curve]  │
└─────────────────────────────────────────────┘
```

### Key Features

1. **Live NFL Data**
   - Real-time scores
   - Game status updates
   - Team information

2. **Over/Under Forecasting**
   - Monte Carlo simulation (10,000 runs)
   - Probability percentages
   - Projected final scores

3. **Visual Analytics**
   - Probability bar charts
   - Score distribution curves
   - Reference lines (current, projected, O/U)

4. **Auto-Refresh**
   - Updates every 60 seconds
   - Non-blocking (app stays responsive)
   - Toggle on/off

## Understanding the Forecast

### What is Over/Under?

The **Over/Under** (or Total) is a betting line predicting the combined final score of both teams.

**Example:**
- O/U Line: 45.5 points
- Current Score: Away 14, Home 10 = 24 total
- Time: 3rd Quarter, 5:30 remaining

The app calculates:
- Probability the final total will be **OVER 45.5**
- Probability the final total will be **UNDER 45.5**
- Projected final score

### Reading the Charts

**Left Chart - Probability Bars:**
- **Green bar** = Over probability
- **Red bar** = Under probability
- **Taller bar** = More likely outcome
- **Numbers** = Percentage probability

**Right Chart - Score Distribution:**
- **Bell curve** = Range of possible final scores
- **Red dashed line** = O/U betting line (45.5)
- **Green solid line** = Current total (24)
- **Orange dashed line** = Projected final (48.2)

**Interpretation:**
If the orange line is right of the red line → Over is favored
If the orange line is left of the red line → Under is favored

### Accuracy

The forecast becomes **more accurate** as the game progresses:
- **Pre-game**: 50/50 (no data yet)
- **1st Quarter**: Low confidence (lots of uncertainty)
- **2nd Quarter**: Moderate confidence
- **3rd/4th Quarter**: High confidence (less time for variance)
- **Final**: 100% accurate (game complete)

## Troubleshooting

### App Won't Start

**Error: "No module named 'requests'"**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

**Error: "Permission denied"**
```bash
chmod +x run.sh
./run.sh
```

### API Issues

**"API key not found"**
- Check that `.env` file exists
- Verify it contains: `SPORTSDATA_API_KEY=f42991bd88e346b79ce40cc8612f8b00`

**"API request failed"**
- Check your internet connection
- Verify API key is valid at [SportsData.io](https://sportsdata.io/)
- You may have hit rate limits (wait a few minutes)

### Display Issues

**Charts not showing**
- This is rare, but try: `pip install --upgrade matplotlib`

**Window too small**
- Resize the window manually
- Or edit `gui.py` line 39: change `"1200x800"` to desired size

## Tips for Best Experience

### During NFL Season

1. **Sunday afternoons** (1pm-4pm ET) - Most games
2. **Sunday night** (8pm ET) - Prime time game
3. **Monday night** (8pm ET) - Monday Night Football
4. **Thursday night** (8pm ET) - Thursday Night Football

### Optimal Usage

- ✅ Enable **Auto-Refresh** during live games
- ✅ Compare **multiple games** by clicking different ones
- ✅ Watch how probabilities **shift with scoring**
- ✅ Notice **confidence increases** as game progresses

### What to Look For

- **Large probability shifts** after scoring plays
- **Tightening distribution** as game nears end
- **Over/Under line accuracy** (is Vegas usually right?)

## Project Structure

Your project contains:

```
Sports Project/
├── main.py              # Start here to run app
├── run.sh               # Or use this script
├── verify_setup.py      # Check if everything works
│
├── src/
│   ├── api_client.py   # Fetches data from SportsData.io
│   ├── gui.py          # Tkinter interface
│   └── simulation.py   # Monte Carlo forecast engine
│
├── Documentation/
│   ├── README.md              # Full documentation
│   ├── QUICKSTART.md          # Quick setup guide
│   ├── GETTING_STARTED.md     # This file
│   └── PROJECT_SUMMARY.md     # Technical summary
│
└── Configuration/
    ├── .env                # Your API key (secure)
    ├── requirements.txt    # Python dependencies
    └── .gitignore         # Git security
```

## Next Steps

### Immediate

1. ✅ Run the app: `./run.sh`
2. ✅ Fetch live data
3. ✅ Explore the interface
4. ✅ Try during an NFL game day

### Learning

- Read [README.md](README.md) for detailed documentation
- Review [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) for technical details
- Check code comments in `src/` files

### Future Enhancements

The app is designed to be expandable:

**Milestone 2:**
- Add NBA, MLB, NHL sports
- Historical data tracking
- Advanced models

**Milestone 3:**
- Database integration
- Multiple simulation strategies
- Export reports

**Milestone 4:**
- Web dashboard
- Mobile app
- Machine learning

## Getting Help

### Check Documentation

1. **Setup issues** → [QUICKSTART.md](QUICKSTART.md)
2. **Usage questions** → [README.md](README.md)
3. **Technical details** → [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
4. **API info** → [SportsData.io Docs](https://sportsdata.io/developers/api-documentation/nfl)

### Verify Setup

Run the verification script:
```bash
./verify_setup.py
```

All checks should pass ✓

### Common Solutions

| Issue | Solution |
|-------|----------|
| Import errors | `pip install -r requirements.txt` |
| API errors | Check `.env` file has correct key |
| No games | Normal during off-season |
| Slow refresh | Expected (60s interval) |
| Charts not updating | Click different game to refresh |

## Best Practices

### Security

- ✅ **Never share** your `.env` file
- ✅ **Don't commit** API keys to git (already in `.gitignore`)
- ✅ **Monitor usage** at SportsData.io dashboard
- ✅ **Respect rate limits** (don't spam refresh)

### Performance

- ✅ Use **Auto-Refresh** during games (not manual clicking)
- ✅ Close app when not in use (to avoid API calls)
- ✅ Check **console logs** if something seems wrong

### Customization

You can modify:
- **Refresh interval**: Edit `.env` → `REFRESH_INTERVAL=60`
- **Simulation runs**: Edit `src/simulation.py` → `self.simulations = 10000`
- **Chart colors**: Edit `src/gui.py` → color values
- **Window size**: Edit `src/gui.py` line 39 → `"1200x800"`

## What Makes This Different?

### Traditional Sports Apps
- Show just scores and odds
- No probability calculations
- Static displays
- No forecasting

### This App
- ✅ **Live probability forecasting**
- ✅ **Statistical simulations** (10,000 runs)
- ✅ **Interactive visualizations**
- ✅ **Real-time updates**
- ✅ **Confidence intervals**
- ✅ **Projected outcomes**

## Success Checklist

Before you start, verify:

- [ ] Verification script passes all checks
- [ ] API key is configured in `.env`
- [ ] Virtual environment exists (`venv/` folder)
- [ ] Dependencies installed (run verification)
- [ ] Can run `./run.sh` successfully

Ready? Let's go!

```bash
cd "/Users/frank/Desktop/Sports Project"
./run.sh
```

---

**Built with Python** 🐍 • **Powered by SportsData.io** 🏈 • **Made for macOS** 🍎

Enjoy your sports forecasting! 📊🏆
