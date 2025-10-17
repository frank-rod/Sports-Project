"""
Main GUI Application for Sports Forecast
Built with Tkinter for cross-platform compatibility
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading
import time
from datetime import datetime
from typing import Optional, List, Dict
import logging

from api_client import SportsDataAPI
from simulation import OverUnderSimulator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SportsAppGUI:
    """Main GUI Application for Sports Forecasting"""

    def __init__(self, root: tk.Tk, api_key: str):
        """
        Initialize the GUI application

        Args:
            root (tk.Tk): Root Tkinter window
            api_key (str): SportsData.io API key
        """
        self.root = root
        self.root.title("Over/Under Sports Forecast - MVP")
        self.root.geometry("1200x800")

        # Initialize API client and simulator
        self.api_client = SportsDataAPI(api_key)
        self.simulator = OverUnderSimulator()

        # State variables
        self.auto_refresh = False
        self.refresh_thread: Optional[threading.Thread] = None
        self.current_games: List[Dict] = []
        self.selected_game: Optional[Dict] = None

        # Setup UI
        self._setup_styles()
        self._create_widgets()
        self._layout_widgets()

        # Protocol for window closing
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)

    def _setup_styles(self):
        """Configure UI styles"""
        style = ttk.Style()
        style.theme_use('default')

        # Configure colors
        style.configure('Header.TLabel', font=('Helvetica', 14, 'bold'))
        style.configure('Status.TLabel', font=('Helvetica', 10))
        style.configure('Data.TLabel', font=('Helvetica', 10))

    def _create_widgets(self):
        """Create all UI widgets"""

        # ===== Top Control Panel =====
        self.control_frame = ttk.LabelFrame(self.root, text="Controls", padding=10)

        # Sport selector
        ttk.Label(self.control_frame, text="Sport:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.sport_var = tk.StringVar(value="NFL")
        self.sport_combo = ttk.Combobox(self.control_frame, textvariable=self.sport_var,
                                        values=["NFL"], state="readonly", width=15)
        self.sport_combo.grid(row=0, column=1, padx=5, pady=5)

        # Fetch button
        self.fetch_button = ttk.Button(self.control_frame, text="Fetch Live Data",
                                       command=self.fetch_data)
        self.fetch_button.grid(row=0, column=2, padx=5, pady=5)

        # Auto-refresh toggle
        self.auto_refresh_var = tk.BooleanVar(value=False)
        self.auto_refresh_check = ttk.Checkbutton(self.control_frame, text="Auto-Refresh (60s)",
                                                  variable=self.auto_refresh_var,
                                                  command=self.toggle_auto_refresh)
        self.auto_refresh_check.grid(row=0, column=3, padx=5, pady=5)

        # Status label
        self.status_label = ttk.Label(self.control_frame, text="Status: Ready",
                                      style='Status.TLabel')
        self.status_label.grid(row=0, column=4, padx=15, pady=5, sticky='w')

        # ===== Middle Section: Games List, Details, and Betting Lines =====
        self.middle_frame = ttk.Frame(self.root)

        # Games list (left side)
        self.games_frame = ttk.LabelFrame(self.middle_frame, text="Live Games", padding=10)

        # Listbox for games
        self.games_listbox = tk.Listbox(self.games_frame, height=15, width=35,
                                        font=('Courier', 10))
        self.games_listbox.pack(side='left', fill='both', expand=True)
        self.games_listbox.bind('<<ListboxSelect>>', self._on_game_select)

        # Scrollbar for games list
        games_scrollbar = ttk.Scrollbar(self.games_frame, orient='vertical',
                                       command=self.games_listbox.yview)
        games_scrollbar.pack(side='right', fill='y')
        self.games_listbox.config(yscrollcommand=games_scrollbar.set)

        # Game details (center)
        self.details_frame = ttk.LabelFrame(self.middle_frame, text="Game Details", padding=10)

        self.details_text = scrolledtext.ScrolledText(self.details_frame, height=15,
                                                      width=40, font=('Courier', 10),
                                                      wrap=tk.WORD)
        self.details_text.pack(fill='both', expand=True)

        # Betting lines (right side) - NEW
        self.betting_frame = ttk.LabelFrame(self.middle_frame, text="Betting Lines", padding=10)

        # Use a text widget with larger font for betting info
        self.betting_text = tk.Text(self.betting_frame, height=15, width=25,
                                    font=('Helvetica', 11, 'bold'),
                                    wrap=tk.WORD, bg='#f0f0f0', relief=tk.FLAT,
                                    state='disabled')
        self.betting_text.pack(fill='both', expand=True, padx=5, pady=5)

        # ===== Bottom Section: Visualization =====
        self.viz_frame = ttk.LabelFrame(self.root, text="Over/Under Probability", padding=10)

        # Create matplotlib figure
        self.figure = Figure(figsize=(10, 4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, self.viz_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)

        # Initialize placeholder chart
        self._plot_placeholder()

    def _layout_widgets(self):
        """Layout all widgets in the window"""
        self.control_frame.pack(fill='x', padx=10, pady=10)

        self.middle_frame.pack(fill='both', expand=True, padx=10, pady=5)
        # Three-column layout: Games (left), Details (center), Betting (right)
        self.games_frame.pack(side='left', fill='both', expand=True, padx=(0, 3))
        self.details_frame.pack(side='left', fill='both', expand=True, padx=(3, 3))
        self.betting_frame.pack(side='left', fill='both', expand=False, padx=(3, 0))

        self.viz_frame.pack(fill='both', expand=True, padx=10, pady=10)

    def update_status(self, message: str):
        """
        Update status label

        Args:
            message (str): Status message
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_label.config(text=f"Status: {message} ({timestamp})")
        self.root.update_idletasks()

    def fetch_data(self):
        """Fetch live game data from API"""
        self.update_status("Fetching data...")
        self.fetch_button.config(state='disabled')

        # Run in separate thread to avoid blocking UI
        thread = threading.Thread(target=self._fetch_data_thread, daemon=True)
        thread.start()

    def _fetch_data_thread(self):
        """Thread function to fetch data"""
        try:
            # Get live scores
            games = self.api_client.get_live_scores()

            if games:
                self.current_games = [self.api_client.parse_game_data(game) for game in games]
                self.root.after(0, self._update_games_list)
                self.root.after(0, lambda: self.update_status(f"Loaded {len(self.current_games)} games"))
            else:
                self.root.after(0, lambda: self.update_status("No games found"))
                self.root.after(0, lambda: messagebox.showwarning("No Data",
                                 "No games found. Check if games are scheduled."))

        except Exception as e:
            logger.error(f"Error fetching data: {e}")
            self.root.after(0, lambda: self.update_status(f"Error: {str(e)}"))
            self.root.after(0, lambda: messagebox.showerror("Error",
                             f"Failed to fetch data:\n{str(e)}"))

        finally:
            self.root.after(0, lambda: self.fetch_button.config(state='normal'))

    def _update_games_list(self):
        """Update the games listbox with current games"""
        self.games_listbox.delete(0, tk.END)

        for game in self.current_games:
            # Format game display
            status = game['status']
            away = game['away_team']
            home = game['home_team']
            away_score = game['away_score'] or 0
            home_score = game['home_score'] or 0

            display = f"{away} {away_score} @ {home} {home_score} ({status})"
            self.games_listbox.insert(tk.END, display)

    def _on_game_select(self, event):
        """Handle game selection from listbox"""
        selection = self.games_listbox.curselection()
        if selection:
            index = selection[0]
            self.selected_game = self.current_games[index]
            self._display_game_details()
            self._display_betting_lines()
            self._update_visualization()

    def _display_game_details(self):
        """Display detailed information about selected game"""
        if not self.selected_game:
            return

        game = self.selected_game
        self.details_text.delete(1.0, tk.END)

        # Format details (without betting lines - moved to separate panel)
        details = f"""
GAME DETAILS
{'=' * 40}

Matchup: {game['away_team_name']} @ {game['home_team_name']}
Status: {game['status']}
Date: {game['date']}
Stadium: {game['stadium']}

SCORE
{'-' * 40}
{game['away_team']}: {game['away_score'] or 0}
{game['home_team']}: {game['home_score'] or 0}

GAME INFO
{'-' * 40}
Quarter: {game['quarter']}
Time Remaining: {game['time_remaining']}
"""

        # Add simulation results if game is live
        if game['status'] not in ['Scheduled', 'Postponed', 'Canceled']:
            current_total = (game['away_score'] or 0) + (game['home_score'] or 0)
            over_under = game['over_under'] or 0

            if over_under > 0:
                # Use new enhanced calculate_probability method
                prob_data = self.simulator.calculate_probability(
                    current_score=current_total,
                    over_under=over_under,
                    status=str(game['status']),
                    period=game['quarter'] if isinstance(game['quarter'], int) else None,
                    time_remaining=str(game['time_remaining'])
                )

                details += f"""
OVER/UNDER FORECAST
{'-' * 40}
Game State: {prob_data['game_state'].title()}
Confidence Level: {prob_data['confidence_level'].title()}

Projected Final: {prob_data['projected_final']}
Over Probability: {prob_data['over_probability_pct']}%
Under Probability: {prob_data['under_probability_pct']}%
Game Progress: {prob_data['game_progress_pct']}%

Confidence Interval (90%):
  Low (5%): {prob_data['confidence_interval_5']:.1f}
  High (95%): {prob_data['confidence_interval_95']:.1f}
  Std Dev: {prob_data['standard_deviation']:.2f}

Points Needed:
  For Over: {prob_data.get('points_needed_over', 0):.1f}
  For Under: {prob_data.get('points_needed_under', 0):.1f}
"""
                # Add warning if present
                if prob_data.get('warning'):
                    details += f"\n⚠ {prob_data['warning']}\n"

        self.details_text.insert(1.0, details)

    def _display_betting_lines(self):
        """Display betting lines in dedicated panel with enhanced formatting"""
        if not self.selected_game:
            return

        game = self.selected_game
        current_total = (game['away_score'] or 0) + (game['home_score'] or 0)
        over_under = game['over_under'] or 0
        point_spread = game['point_spread'] or 0

        # Enable editing to update content
        self.betting_text.config(state='normal')
        self.betting_text.delete(1.0, tk.END)

        # Configure text tags for different styles
        self.betting_text.tag_config('header', font=('Helvetica', 14, 'bold'), foreground='#2c3e50')
        self.betting_text.tag_config('label', font=('Helvetica', 10), foreground='#7f8c8d')
        self.betting_text.tag_config('value', font=('Helvetica', 16, 'bold'), foreground='#2980b9')
        self.betting_text.tag_config('current', font=('Helvetica', 14, 'bold'), foreground='#27ae60')
        self.betting_text.tag_config('separator', foreground='#bdc3c7')

        # Insert content with tags (no separators for better display compatibility)
        self.betting_text.insert(tk.END, "BETTING LINES\n\n", 'header')

        # Over/Under
        self.betting_text.insert(tk.END, "Over/Under\n", 'label')
        self.betting_text.insert(tk.END, f"{over_under}\n\n", 'value')

        # Point Spread
        self.betting_text.insert(tk.END, "Point Spread\n", 'label')
        spread_display = f"{point_spread:+.1f}" if point_spread != 0 else "EVEN"
        self.betting_text.insert(tk.END, f"{spread_display}\n\n", 'value')

        # Current Total
        self.betting_text.insert(tk.END, "Current Total\n", 'label')
        self.betting_text.insert(tk.END, f"{current_total}\n\n", 'current')

        # Distance from O/U line
        if over_under > 0:
            distance = current_total - over_under
            if distance > 0:
                status = f"+{distance:.1f} (Over)"
                color = '#27ae60'  # green
            elif distance < 0:
                status = f"{distance:.1f} (Under)"
                color = '#e74c3c'  # red
            else:
                status = "PUSH"
                color = '#f39c12'  # orange

            self.betting_text.tag_config('status', font=('Helvetica', 12, 'bold'), foreground=color)
            self.betting_text.insert(tk.END, status + "\n", 'status')

        # Disable editing after update
        self.betting_text.config(state='disabled')

    def _update_visualization(self):
        """Update the matplotlib visualization"""
        if not self.selected_game:
            self._plot_placeholder()
            return

        game = self.selected_game
        current_total = (game['away_score'] or 0) + (game['home_score'] or 0)
        over_under = game['over_under'] or 0

        if over_under == 0 or game['status'] in ['Scheduled', 'Postponed', 'Canceled']:
            self._plot_placeholder()
            return

        # Calculate probability using enhanced method
        prob_data = self.simulator.calculate_probability(
            current_score=current_total,
            over_under=over_under,
            status=str(game['status']),
            period=game['quarter'] if isinstance(game['quarter'], int) else None,
            time_remaining=str(game['time_remaining'])
        )

        # Clear figure
        self.figure.clear()

        # Create subplots
        ax1 = self.figure.add_subplot(121)
        ax2 = self.figure.add_subplot(122)

        # Plot 1: Probability bars with confidence indicator
        categories = ['Over', 'Under']
        probabilities = [prob_data['over_probability_pct'], prob_data['under_probability_pct']]
        colors = ['#2ecc71' if probabilities[0] > probabilities[1] else '#95a5a6',
                  '#e74c3c' if probabilities[1] > probabilities[0] else '#95a5a6']

        ax1.bar(categories, probabilities, color=colors, alpha=0.7, edgecolor='black')
        ax1.set_ylabel('Probability (%)', fontsize=10)
        confidence = prob_data.get('confidence_level', 'unknown')
        ax1.set_title(f'Over/Under Probabilities\n(Confidence: {confidence.title()})',
                     fontsize=11, fontweight='bold')
        ax1.set_ylim(0, 100)
        ax1.grid(axis='y', alpha=0.3)

        # Add percentage labels on bars
        for i, v in enumerate(probabilities):
            ax1.text(i, v + 2, f'{v:.1f}%', ha='center', fontweight='bold')

        # Plot 2: Score progression with confidence intervals
        progress = prob_data['game_progress_pct']
        if progress > 0:
            scores, densities = self.simulator.generate_probability_distribution(
                current_total, over_under, progress / 100, prob_data['projected_final']
            )

            # Plot distribution
            ax2.fill_between(scores, densities, alpha=0.3, color='blue', label='Probability')
            ax2.plot(scores, densities, color='blue', linewidth=2)

            # Add reference lines
            ax2.axvline(over_under, color='red', linestyle='--', linewidth=2,
                       label=f'O/U Line: {over_under}')
            ax2.axvline(current_total, color='green', linestyle='-', linewidth=2,
                       label=f'Current: {current_total}')
            ax2.axvline(prob_data['projected_final'], color='orange', linestyle='--',
                       linewidth=2, label=f'Projected: {prob_data["projected_final"]:.1f}')

            # Add confidence interval shading
            ci_5 = prob_data.get('confidence_interval_5', 0)
            ci_95 = prob_data.get('confidence_interval_95', 0)
            if ci_5 and ci_95:
                ax2.axvspan(ci_5, ci_95, alpha=0.1, color='purple',
                           label=f'90% CI: [{ci_5:.0f}, {ci_95:.0f}]')

            ax2.set_xlabel('Total Points', fontsize=10)
            ax2.set_ylabel('Probability Density', fontsize=10)
            ax2.set_title('Score Distribution & Confidence Interval', fontsize=11, fontweight='bold')
            ax2.legend(fontsize=7, loc='upper left')
            ax2.grid(alpha=0.3)

        self.figure.tight_layout()
        self.canvas.draw()

    def _plot_placeholder(self):
        """Plot placeholder chart when no game is selected"""
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        ax.text(0.5, 0.5, 'Select a game to view Over/Under forecast',
               ha='center', va='center', fontsize=14, color='gray')
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')

        self.canvas.draw()

    def toggle_auto_refresh(self):
        """Toggle auto-refresh functionality"""
        self.auto_refresh = self.auto_refresh_var.get()

        if self.auto_refresh:
            self.update_status("Auto-refresh enabled")
            self._start_auto_refresh()
        else:
            self.update_status("Auto-refresh disabled")

    def _start_auto_refresh(self):
        """Start auto-refresh in background thread"""
        if self.auto_refresh:
            self.fetch_data()
            # Schedule next refresh
            self.root.after(60000, self._start_auto_refresh)  # 60 seconds

    def _on_closing(self):
        """Handle window closing event"""
        self.auto_refresh = False
        self.root.destroy()

    def run(self):
        """Start the GUI application"""
        logger.info("Starting Sports Forecast GUI")
        self.update_status("Ready - Click 'Fetch Live Data' to begin")
        self.root.mainloop()
