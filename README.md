# Over/Under Sports Forecast GUI App

A Python-based desktop application for tracking live NFL games and forecasting over/under probabilities using real-time data and statistical simulations.

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Windows%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

- **Live NFL Game Tracking**: Real-time game data from SportsData.io API
- **Over/Under Probability Forecasting**: Monte Carlo simulations for probability calculations
- **Interactive GUI**: Clean Tkinter interface with game selection and details
- **Data Visualization**: Embedded Matplotlib charts showing probabilities and score distributions
- **Auto-Refresh**: Automatic data updates every 60 seconds
- **Secure API Key Management**: Environment variable configuration

## Screenshots

### Main Interface
The application displays:
- Live game list with scores
- Detailed game information
- Over/under probability charts
- Score distribution visualization

## Requirements

- **Python**: 3.8 or higher
- **macOS**: 10.14+ (Mojave or later)
- **SportsData.io API Key**: [Get your free key here](https://sportsdata.io/)

## Installation

### 1. Clone or Download the Project

```bash
cd "/Users/frank/Desktop/Sports Project"
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
```

### 3. Activate Virtual Environment

**On macOS/Linux:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Key

The `.env` file has already been created with your API key. If you need to change it:

```bash
# Edit .env file
SPORTSDATA_API_KEY=your_api_key_here
```

**Security Note**: Never commit the `.env` file to version control. It's already included in `.gitignore`.

## Usage

### Running the Application

```bash
python main.py
```

Or make it executable:

```bash
chmod +x main.py
./main.py
```

### Using the Interface

1. **Fetch Live Data**: Click "Fetch Live Data" to retrieve current NFL games
2. **Select a Game**: Click on any game in the list to view details
3. **View Forecast**: See over/under probabilities and score distribution
4. **Auto-Refresh**: Enable the checkbox to automatically refresh every 60 seconds

### Understanding the Visualization

- **Left Chart**: Bar chart showing Over/Under probabilities
- **Right Chart**: Score distribution curve with:
  - **Red dashed line**: Over/Under betting line
  - **Green solid line**: Current total score
  - **Orange dashed line**: Projected final total

## Project Structure

```
Sports Project/
├── main.py                 # Application entry point
├── .env                    # API key configuration (secure)
├── .env.example           # Example configuration file
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── .gitignore            # Git ignore rules
│
├── src/                  # Source code
│   ├── api_client.py    # SportsData.io API client
│   ├── gui.py           # Tkinter GUI interface
│   └── simulation.py    # Over/under probability simulator
│
├── utils/               # Utility functions (future use)
├── data/                # Data storage (future use)
└── venv/                # Virtual environment (not in git)
```

## How It Works

### 1. API Data Fetching
The application connects to SportsData.io to retrieve:
- Current season and week information
- Live game scores and status
- Over/under betting lines
- Game timing and progress

### 2. Probability Calculation
The simulator uses:
- **Monte Carlo Simulation**: 10,000 iterations to calculate probabilities
- **Game Progress**: Adjusts uncertainty based on time remaining
- **Statistical Modeling**: Normal distribution with dynamic standard deviation

### 3. Visualization
Real-time charts update with:
- Probability bars for Over/Under outcomes
- Score distribution curves
- Key reference lines (current, projected, O/U line)

## Dependencies

```
requests==2.31.0          # API calls
pandas==2.2.0             # Data manipulation
numpy==1.26.3             # Numerical computing
matplotlib==3.8.2         # Visualization
python-dotenv==1.0.0      # Environment variables
Pillow==10.2.0            # Image handling
```

## API Information

### SportsData.io

This application uses the SportsData.io NFL API:
- **Endpoint**: `https://api.sportsdata.io/v3/nfl`
- **Authentication**: API key in header (`Ocp-Apim-Subscription-Key`)
- **Rate Limits**: Check your plan's limits
- **Documentation**: [SportsData.io Docs](https://sportsdata.io/developers/api-documentation/nfl)

### API Endpoints Used

- `/scores/json/CurrentSeason` - Get current NFL season
- `/scores/json/CurrentWeek` - Get current week number
- `/scores/json/ScoresByWeek/{season}/{week}` - Get game scores

## Troubleshooting

### "Module not found" Error
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### "API key not found" Error
- Check that `.env` file exists in project root
- Verify the file contains: `SPORTSDATA_API_KEY=your_actual_key`
- Ensure no extra spaces or quotes around the key

### "No games found" Warning
- This is normal during off-season or between game days
- Check [NFL Schedule](https://www.nfl.com/schedules/) for game times
- The API returns games for the current week

### GUI Window Doesn't Appear (macOS)
```bash
# Try running with pythonw instead
pythonw main.py
```

### Matplotlib Backend Issues
If charts don't display, try setting the backend:
```bash
# Add to ~/.matplotlib/matplotlibrc
backend: TkAgg
```

## Future Enhancements (Roadmap)

### Milestone 2
- [ ] Add more sports (NBA, MLB, NHL)
- [ ] Historical data analysis
- [ ] Advanced statistical models
- [ ] User preferences saving

### Milestone 3
- [ ] Database integration for data storage
- [ ] Multiple simulation strategies
- [ ] Betting strategy recommendations
- [ ] Export reports to PDF/CSV

### Milestone 4
- [ ] Web dashboard version
- [ ] Mobile notifications
- [ ] Machine learning predictions
- [ ] Social sharing features

## Development

### Running Tests (Future)
```bash
pytest tests/
```

### Code Style
```bash
# Format code
black src/

# Lint code
pylint src/
```

### Adding New Sports

1. Create new API endpoint in `api_client.py`
2. Add sport to dropdown in `gui.py`
3. Update simulation logic if needed for sport-specific rules

## Contributing

This is currently a personal MVP project. For suggestions or issues:

1. Document the issue clearly
2. Provide steps to reproduce
3. Include system information (OS, Python version)

## License

This project is provided as-is for educational and personal use.

**Important**:
- Comply with SportsData.io's terms of service
- Do not use for commercial purposes without proper licensing
- Respect API rate limits

## Credits

- **API Provider**: [SportsData.io](https://sportsdata.io/)
- **Frameworks**: Python, Tkinter, Matplotlib
- **Statistical Methods**: Monte Carlo simulation

## Support

For issues related to:
- **API Access**: Contact SportsData.io support
- **Application Bugs**: Check console logs and error messages
- **Feature Requests**: Document and prioritize for future milestones

## Changelog

### Version 1.0.0 (MVP) - 2025-10-15
- Initial release
- NFL game tracking
- Basic over/under probability calculation
- Tkinter GUI with Matplotlib integration
- Auto-refresh functionality
- Secure API key management

---

**Built with Python** 🐍 | **Powered by SportsData.io** 🏈 | **Made on macOS** 🍎
