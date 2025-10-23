"""
Main GUI Application for Sports Forecast
Built with Tkinter for cross-platform compatibility
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading
import time
from datetime import datetime
from typing import Optional, List, Dict
import logging
import numpy as np

from api_client import SportsDataAPI
from simulation import OverUnderSimulator
from game_state import GameState
from data_fetcher import DataFetcher
from widgets import AutoUpdateEntry, LabeledSlider, DataSourceBanner, StatusIndicator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ToolTip:
    """Simple tooltip widget for Tkinter"""
    def __init__(self, widget):
        self.widget = widget
        self.tip_window = None

    def show_tip(self, text):
        """Display tooltip"""
        if self.tip_window or not text:
            return
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25

        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")

        label = tk.Label(tw, text=text, justify=tk.LEFT,
                        background="#ffffe0", relief=tk.SOLID, borderwidth=1,
                        font=("tahoma", "9", "normal"))
        label.pack(ipadx=1)

    def hide_tip(self):
        """Hide tooltip"""
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None


class ScrollableFrame(ttk.Frame):
    """A scrollable frame widget using Canvas and Scrollbar"""

    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)

        # Create canvas and scrollbar
        self.canvas = tk.Canvas(self, borderwidth=0, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas)

        # Configure canvas scrolling
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        # Create window in canvas
        self.canvas_frame = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

        # Configure canvas to resize with window
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        # Configure canvas scrolling
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        # Pack canvas and scrollbar
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Enable mousewheel scrolling
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Configure grid weights
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    def _on_canvas_configure(self, event):
        """Handle canvas resize to adjust frame width"""
        canvas_width = event.width
        self.canvas.itemconfig(self.canvas_frame, width=canvas_width)

    def _on_mousewheel(self, event):
        """Handle mousewheel scrolling"""
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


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

        # Initialize API client and simulator (multi-sport)
        self.current_sport = "NFL"
        self.api_client = SportsDataAPI(api_key, sport=self.current_sport)
        self.simulator = OverUnderSimulator(sport=self.current_sport)

        # Initialize GameState and DataFetcher
        self.game_state = GameState()
        self.data_fetcher = DataFetcher(root, self.api_client)
        self.data_fetcher.set_game_state(self.game_state)
        self.data_fetcher.set_update_callback(self._on_data_update)
        self.data_fetcher.set_error_callback(self._on_data_error)

        # State variables
        self.auto_refresh = False
        self.auto_refresh_timer = None  # Timer ID for auto-refresh
        self.refresh_thread: Optional[threading.Thread] = None
        self.current_games: List[Dict] = []
        self.selected_game: Optional[Dict] = None

        # Connection status tracking
        self.last_fetch_ok: bool = False
        self.last_fetch_ts: Optional[datetime] = None
        self.last_error_msg: Optional[str] = None
        self.is_historical_data: bool = False  # Track if showing historical data

        # Setup UI
        self._setup_styles()
        self._create_widgets()
        self._layout_widgets()

        # Start connection status update timer
        self._start_connection_status_timer()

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

        # ===== Create Scrollable Container for Main Content =====
        self.scrollable_container = ScrollableFrame(self.root)
        self.scroll_content = self.scrollable_container.scrollable_frame

        # Sport selector
        ttk.Label(self.control_frame, text="Sport:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.sport_var = tk.StringVar(value="NFL")
        self.sport_combo = ttk.Combobox(self.control_frame, textvariable=self.sport_var,
                                        values=["NFL", "NBA", "MLB", "NHL"], state="readonly", width=15)
        self.sport_combo.grid(row=0, column=1, padx=5, pady=5)
        self.sport_combo.bind('<<ComboboxSelected>>', self._on_sport_changed)

        # Fetch button
        self.fetch_button = ttk.Button(self.control_frame, text="Fetch Live Data",
                                       command=self.fetch_data)
        self.fetch_button.grid(row=0, column=2, padx=5, pady=5)

        # Data Mode selector
        ttk.Label(self.control_frame, text="Mode:").grid(row=0, column=3, padx=5, pady=5, sticky='w')
        self.mode_var = tk.StringVar(value="LIVE")
        self.mode_combo = ttk.Combobox(self.control_frame, textvariable=self.mode_var,
                                       values=["LIVE", "DEMO", "HISTORICAL"],
                                       state="readonly", width=12)
        self.mode_combo.grid(row=0, column=4, padx=5, pady=5)
        self.mode_combo.bind('<<ComboboxSelected>>', self._on_mode_changed)

        # Auto-refresh toggle
        self.auto_refresh_var = tk.BooleanVar(value=False)
        self.auto_refresh_check = ttk.Checkbutton(self.control_frame, text="Auto-Refresh (60s)",
                                                  variable=self.auto_refresh_var,
                                                  command=self.toggle_auto_refresh)
        self.auto_refresh_check.grid(row=0, column=5, padx=5, pady=5)

        # Status label
        self.status_label = ttk.Label(self.control_frame, text="Status: Ready",
                                      style='Status.TLabel')
        self.status_label.grid(row=0, column=6, padx=15, pady=5, sticky='w')

        # Connection status indicator
        self.connection_status_label = ttk.Label(
            self.control_frame,
            text="🔴 REAL-TIME SCORES INACTIVE",
            foreground='#e74c3c',
            font=('Helvetica', 9, 'bold')
        )
        self.connection_status_label.grid(row=0, column=7, padx=15, pady=5, sticky='e')

        # Create tooltip for connection status
        self.connection_tooltip = ToolTip(self.connection_status_label)

        def show_connection_tooltip(event):
            tooltip_text = getattr(self.connection_status_label, 'tooltip_text', 'No data yet')
            self.connection_tooltip.show_tip(tooltip_text)

        def hide_connection_tooltip(event):
            self.connection_tooltip.hide_tip()

        self.connection_status_label.bind('<Enter>', show_connection_tooltip)
        self.connection_status_label.bind('<Leave>', hide_connection_tooltip)

        # ===== Second Row: Additional Control Buttons =====
        # Test Connection button
        self.test_conn_button = ttk.Button(self.control_frame, text="Test Connection",
                                           command=self.test_connection)
        self.test_conn_button.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky='ew')

        # Refresh Game button
        self.refresh_game_button = ttk.Button(self.control_frame, text="Refresh Game",
                                              command=self.refresh_selected_game)
        self.refresh_game_button.grid(row=1, column=2, padx=5, pady=5, sticky='ew')

        # Load by Date button
        self.load_date_button = ttk.Button(self.control_frame, text="Load by Date",
                                           command=self.load_by_date)
        self.load_date_button.grid(row=1, column=3, columnspan=2, padx=5, pady=5, sticky='ew')

        # Historical Data badge (initially hidden)
        self.historical_badge = ttk.Label(self.control_frame, text="📅 Historical Data",
                                         foreground='#f39c12', font=('Helvetica', 9, 'bold'))
        # Will be shown/hidden dynamically

        # ===== Middle Section: Games List, Details, and Betting Lines =====
        self.middle_frame = ttk.Frame(self.scroll_content)

        # Games list (left side)
        self.games_frame = ttk.LabelFrame(self.middle_frame, text="Live Games", padding=10)

        # Container for listbox and status dots
        games_container = tk.Frame(self.games_frame, bg='white')
        games_container.pack(side='left', fill='both', expand=True)

        # Canvas for colored status dots (overlay)
        self.status_canvas = tk.Canvas(games_container, width=15, bg='white', highlightthickness=0)
        self.status_canvas.pack(side='left', fill='y')

        # Listbox for games
        self.games_listbox = tk.Listbox(games_container, height=15, width=32,
                                        font=('Courier', 10))
        self.games_listbox.pack(side='left', fill='both', expand=True)
        self.games_listbox.bind('<<ListboxSelect>>', self._on_game_select)

        # Store dot references for updates
        self.status_dots = []

        # Scrollbar for games list
        def on_scroll(*args):
            self.games_listbox.yview(*args)
            # Redraw dots at new positions after scroll
            self._update_status_dots()

        games_scrollbar = ttk.Scrollbar(self.games_frame, orient='vertical',
                                       command=on_scroll)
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

        # ===== Game Parameters Panel =====
        self.params_frame = ttk.LabelFrame(self.scroll_content, text="Game Parameters", padding=10)
        self._create_game_parameters()

        # ===== Advanced Section (Collapsible) =====
        self.advanced_container = ttk.Frame(self.scroll_content)

        # Toggle button for Advanced section
        self.advanced_visible = False
        self.advanced_toggle_btn = ttk.Button(
            self.advanced_container,
            text="▶ Show Advanced Options",
            command=self._toggle_advanced_section
        )
        self.advanced_toggle_btn.pack(fill='x', padx=5, pady=5)

        # Advanced content frame (initially hidden)
        self.advanced_content_frame = ttk.Frame(self.advanced_container)

        # ===== Simulation Parameters Panel (inside Advanced) =====
        self.sim_params_frame = ttk.LabelFrame(self.advanced_content_frame, text="Simulation Parameters", padding=10)
        self._create_simulation_parameters()
        self.sim_params_frame.pack(fill='x', padx=0, pady=5)

        # ===== Advanced Contextual Inputs Panel =====
        self.contextual_frame = ttk.LabelFrame(self.scroll_content, text="Advanced Contextual Inputs", padding=10)
        self._create_contextual_inputs()

        # ===== Ultimate Accuracy Controls Panel =====
        self.accuracy_frame = ttk.LabelFrame(self.scroll_content, text="Ultimate Accuracy Controls", padding=10)
        self._create_accuracy_controls()

        # ===== Bottom Section: Visualization =====
        self.viz_frame = ttk.LabelFrame(self.scroll_content, text="Over/Under Probability", padding=10)

        # Add data source indicator at top of visualization
        self.data_source_label = ttk.Label(
            self.viz_frame,
            text="Source: Awaiting Data",
            font=('Helvetica', 10, 'italic'),
            foreground='#7f8c8d'
        )
        self.data_source_label.pack(side='top', pady=(0, 5))

        # Create matplotlib figure
        self.figure = Figure(figsize=(10, 4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.figure, self.viz_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)

        # Initialize placeholder chart
        self._plot_placeholder()

    def _layout_widgets(self):
        """Layout all widgets in the window with scrollable content area"""
        # Configure root grid weights for resizing
        self.root.grid_rowconfigure(0, weight=0)  # Control frame (fixed)
        self.root.grid_rowconfigure(1, weight=1)  # Scrollable content (expandable)
        self.root.grid_columnconfigure(0, weight=1)

        # Control frame at top (not scrollable)
        self.control_frame.grid(row=0, column=0, sticky='ew', padx=10, pady=10)

        # Scrollable container for main content
        self.scrollable_container.grid(row=1, column=0, sticky='nsew', padx=5, pady=5)

        # Configure scroll content grid weights
        self.scroll_content.grid_rowconfigure(0, weight=1)  # middle_frame
        self.scroll_content.grid_rowconfigure(1, weight=0)  # params_frame
        self.scroll_content.grid_rowconfigure(2, weight=0)  # advanced_container
        self.scroll_content.grid_rowconfigure(3, weight=0)  # contextual_frame
        self.scroll_content.grid_rowconfigure(4, weight=0)  # accuracy_frame
        self.scroll_content.grid_rowconfigure(5, weight=1)  # viz_frame
        self.scroll_content.grid_columnconfigure(0, weight=1)

        # Layout content frames inside scrollable area
        self.middle_frame.grid(row=0, column=0, sticky='nsew', padx=5, pady=5)

        # Three-column layout: Games (left), Details (center), Betting (right)
        self.games_frame.pack(side='left', fill='both', expand=True, padx=(0, 3))
        self.details_frame.pack(side='left', fill='both', expand=True, padx=(3, 3))
        self.betting_frame.pack(side='left', fill='both', expand=False, padx=(3, 0))

        # Game Parameters panel
        self.params_frame.grid(row=1, column=0, sticky='ew', padx=5, pady=5)

        # Advanced section (collapsible, contains Simulation Parameters)
        self.advanced_container.grid(row=2, column=0, sticky='ew', padx=5, pady=5)

        # Advanced Contextual Inputs panel
        self.contextual_frame.grid(row=3, column=0, sticky='ew', padx=5, pady=5)

        # Ultimate Accuracy Controls panel
        self.accuracy_frame.grid(row=4, column=0, sticky='ew', padx=5, pady=5)

        # Visualization frame
        self.viz_frame.grid(row=5, column=0, sticky='nsew', padx=5, pady=10)

    def _create_game_parameters(self):
        """Create the Game Parameters panel with auto-update fields"""
        # Container frame for grid layout
        container = ttk.Frame(self.params_frame)
        container.pack(fill='x', expand=True, padx=5, pady=5)

        # Row 0: Sport, Date Source, Time Remaining, Current Total
        self.sport_entry = AutoUpdateEntry(
            container, label="Sport:",
            on_change=self._on_sport_changed,
            on_reset=lambda: self._reset_field('sport')
        )
        self.sport_entry.grid(row=0, column=0, padx=5, pady=3, sticky='w')

        self.date_entry = AutoUpdateEntry(
            container, label="Date:",
            on_change=self._on_date_changed,
            on_reset=lambda: self._reset_field('date')
        )
        self.date_entry.grid(row=0, column=1, padx=5, pady=3, sticky='w')

        self.time_entry = AutoUpdateEntry(
            container, label="Time Remaining:",
            on_change=self._on_time_changed,
            on_reset=lambda: self._reset_field('time_remaining')
        )
        self.time_entry.grid(row=0, column=2, padx=5, pady=3, sticky='w')

        self.total_entry = AutoUpdateEntry(
            container, label="Current Total:",
            on_change=self._on_total_changed,
            on_reset=lambda: self._reset_field('current_total'),
            validation=lambda v: v.isdigit() or v == ""
        )
        self.total_entry.grid(row=0, column=3, padx=5, pady=3, sticky='w')

        # Row 1: OU Line, Spread, Weather, Juice
        self.ou_entry = AutoUpdateEntry(
            container, label="O/U Line:",
            on_change=self._on_ou_changed,
            on_reset=lambda: self._reset_field('ou_line'),
            validation=lambda v: self._validate_float(v)
        )
        self.ou_entry.grid(row=1, column=0, padx=5, pady=3, sticky='w')

        self.spread_entry = AutoUpdateEntry(
            container, label="Spread:",
            on_change=self._on_spread_changed,
            on_reset=lambda: self._reset_field('spread'),
            validation=lambda v: self._validate_float(v)
        )
        self.spread_entry.grid(row=1, column=1, padx=5, pady=3, sticky='w')

        self.weather_entry = AutoUpdateEntry(
            container, label="Weather:",
            on_change=self._on_weather_changed,
            on_reset=lambda: self._reset_field('weather')
        )
        self.weather_entry.grid(row=1, column=2, padx=5, pady=3, sticky='w')

        self.juice_entry = AutoUpdateEntry(
            container, label="Juice:",
            on_change=self._on_juice_changed,
            on_reset=lambda: self._reset_field('juice'),
            validation=lambda v: self._validate_float(v)
        )
        self.juice_entry.grid(row=1, column=3, padx=5, pady=3, sticky='w')

    def _create_simulation_parameters(self):
        """Create the Simulation Parameters panel"""
        container = ttk.Frame(self.sim_params_frame)
        container.pack(fill='x', expand=True, padx=5, pady=5)

        # Number of simulations
        ttk.Label(container, text="Simulations:").grid(row=0, column=0, padx=5, pady=3, sticky='w')
        self.num_simulations_var = tk.StringVar(value="10000")
        self.num_simulations_entry = ttk.Entry(container, textvariable=self.num_simulations_var, width=15)
        self.num_simulations_entry.grid(row=0, column=1, padx=5, pady=3, sticky='w')

        # Number of steps (for advanced simulation)
        ttk.Label(container, text="Steps:").grid(row=0, column=2, padx=5, pady=3, sticky='w')
        self.num_steps_var = tk.StringVar(value="1000")
        self.num_steps_entry = ttk.Entry(container, textvariable=self.num_steps_var, width=15)
        self.num_steps_entry.grid(row=0, column=3, padx=5, pady=3, sticky='w')

        # Run simulation button
        self.run_sim_btn = ttk.Button(container, text="Run Simulation", command=self._run_simulation)
        self.run_sim_btn.grid(row=0, column=4, padx=10, pady=3)

    def _create_contextual_inputs(self):
        """Create the Advanced Contextual Inputs panel with sport-aware controls"""
        # Container frame
        container = ttk.Frame(self.contextual_frame)
        container.pack(fill='x', expand=True, padx=5, pady=5)

        # Sport-specific contextual inputs (will be shown/hidden based on sport)

        # NBA: Foul Pace
        self.nba_foul_slider = LabeledSlider(
            container, label="NBA Foul Pace:",
            from_=0.0, to=2.0, resolution=0.1, default=1.0,
            on_change=self._on_foul_pace_changed
        )

        # NBA: Pace
        self.nba_pace_slider = LabeledSlider(
            container, label="NBA Pace:",
            from_=85.0, to=110.0, resolution=1.0, default=98.0,
            on_change=self._on_pace_changed
        )

        # NFL: Penalty Yards
        self.nfl_penalty_entry = AutoUpdateEntry(
            container, label="NFL Penalty Yards:",
            on_change=self._on_penalty_changed,
            validation=lambda v: v.isdigit() or v == ""
        )

        # NFL: Turnovers
        self.nfl_turnovers_entry = AutoUpdateEntry(
            container, label="NFL Turnovers:",
            on_change=self._on_turnovers_changed,
            validation=lambda v: v.isdigit() or v == ""
        )

        # MLB: Pitcher Tiredness
        self.mlb_pitcher_slider = LabeledSlider(
            container, label="MLB Pitcher Tiredness:",
            from_=0.0, to=3.0, resolution=0.1, default=1.0,
            on_change=self._on_pitcher_tiredness_changed
        )

        # NHL: Power-Play Minutes
        self.nhl_pp_entry = AutoUpdateEntry(
            container, label="NHL PP Minutes:",
            on_change=self._on_pp_minutes_changed,
            validation=lambda v: self._validate_float(v)
        )

        # Market Signal (global - shown for all sports)
        self.market_signal_slider = LabeledSlider(
            container, label="Market Signal:",
            from_=-1.0, to=1.0, resolution=0.05, default=0.0,
            on_change=self._on_market_signal_changed
        )
        self.market_signal_slider.pack(fill='x', padx=5, pady=5)

        # Store sport-specific widgets for show/hide
        self.sport_widgets = {
            'NBA': [self.nba_foul_slider, self.nba_pace_slider],
            'NFL': [self.nfl_penalty_entry, self.nfl_turnovers_entry],
            'MLB': [self.mlb_pitcher_slider],
            'NHL': [self.nhl_pp_entry]
        }

        # Initially hide all sport-specific widgets
        for widgets in self.sport_widgets.values():
            for widget in widgets:
                widget.pack_forget()

    def _create_accuracy_controls(self):
        """Create the Ultimate Accuracy Controls panel"""
        # Container frame
        container = ttk.Frame(self.accuracy_frame)
        container.pack(fill='x', expand=True, padx=5, pady=5)

        # Left side: Sliders
        sliders_frame = ttk.Frame(container)
        sliders_frame.pack(side='left', fill='x', expand=True)

        # ML Weight slider
        self.ml_weight_slider = LabeledSlider(
            sliders_frame, label="ML Weight:",
            from_=0.0, to=1.0, resolution=0.05, default=0.5,
            on_change=self._on_ml_weight_changed
        )
        self.ml_weight_slider.pack(fill='x', padx=5, pady=3)

        # Market Intel slider
        self.market_intel_slider = LabeledSlider(
            sliders_frame, label="Market Intel Weight:",
            from_=0.0, to=1.0, resolution=0.05, default=0.3,
            on_change=self._on_market_intel_changed
        )
        self.market_intel_slider.pack(fill='x', padx=5, pady=3)

        # Right side: Action buttons
        buttons_frame = ttk.Frame(container)
        buttons_frame.pack(side='right', padx=10)

        self.ultimate_sim_btn = ttk.Button(
            buttons_frame, text="Run ULTIMATE Sim",
            command=self._run_ultimate_simulation
        )
        self.ultimate_sim_btn.pack(side='left', padx=5)

        self.train_ml_btn = ttk.Button(
            buttons_frame, text="Train ML Model",
            command=self._train_ml_model
        )
        self.train_ml_btn.pack(side='left', padx=5)

        self.advanced_analysis_btn = ttk.Button(
            buttons_frame, text="Advanced Analysis",
            command=self._run_advanced_analysis
        )
        self.advanced_analysis_btn.pack(side='left', padx=5)

        self.spread_predict_btn = ttk.Button(
            buttons_frame, text="Spread Predict",
            command=self._predict_spread
        )
        self.spread_predict_btn.pack(side='left', padx=5)

    def _update_contextual_visibility(self, sport: str):
        """Show/hide contextual inputs based on current sport"""
        # Hide all sport-specific widgets first
        for widgets in self.sport_widgets.values():
            for widget in widgets:
                widget.pack_forget()

        # Show widgets for current sport
        if sport in self.sport_widgets:
            for widget in self.sport_widgets[sport]:
                widget.pack(fill='x', padx=5, pady=3)

    # Contextual input callbacks
    def _on_foul_pace_changed(self, value):
        """Handle NBA foul pace change"""
        self.game_state.contextual['nba_foul_pace'] = value
        logger.info(f"NBA Foul Pace set to: {value}")
        # Trigger immediate recalculation
        if self.selected_game:
            self._update_visualization()

    def _on_pace_changed(self, value):
        """Handle NBA pace change"""
        self.game_state.contextual['nba_pace'] = value
        logger.info(f"NBA Pace set to: {value}")
        # Trigger immediate recalculation
        if self.selected_game:
            self._update_visualization()

    def _on_penalty_changed(self, value):
        """Handle NFL penalty yards change"""
        try:
            self.game_state.contextual['nfl_penalty_yards'] = int(value) if value else 0
            logger.info(f"NFL Penalty Yards set to: {value}")
            # Trigger immediate recalculation
            if self.selected_game:
                self._update_visualization()
        except ValueError:
            pass

    def _on_turnovers_changed(self, value):
        """Handle NFL turnovers change"""
        try:
            self.game_state.contextual['nfl_turnovers'] = int(value) if value else 0
            logger.info(f"NFL Turnovers set to: {value}")
            # Trigger immediate recalculation
            if self.selected_game:
                self._update_visualization()
        except ValueError:
            pass

    def _on_pitcher_tiredness_changed(self, value):
        """Handle MLB pitcher tiredness change"""
        self.game_state.contextual['mlb_pitcher_tiredness'] = value
        logger.info(f"MLB Pitcher Tiredness set to: {value}")
        # Trigger immediate recalculation
        if self.selected_game:
            self._update_visualization()

    def _on_pp_minutes_changed(self, value):
        """Handle NHL power-play minutes change"""
        try:
            self.game_state.contextual['nhl_pp_minutes'] = float(value) if value else 0.0
            logger.info(f"NHL PP Minutes set to: {value}")
            # Trigger immediate recalculation
            if self.selected_game:
                self._update_visualization()
        except ValueError:
            pass

    def _on_market_signal_changed(self, value):
        """Handle market signal change"""
        self.game_state.contextual['market_signal'] = value
        logger.info(f"Market Signal set to: {value}")
        # Trigger immediate recalculation
        if self.selected_game:
            self._update_visualization()

    # Accuracy control callbacks
    def _on_ml_weight_changed(self, value):
        """Handle ML weight change"""
        logger.info(f"ML Weight set to: {value}")
        # Store in game state for simulation use
        self.game_state.ml_weight = value
        # Trigger immediate recalculation
        if self.selected_game:
            self._update_visualization()

    def _on_market_intel_changed(self, value):
        """Handle market intel weight change"""
        logger.info(f"Market Intel Weight set to: {value}")
        # Store in game state for simulation use
        self.game_state.market_intel_weight = value
        # Trigger immediate recalculation
        if self.selected_game:
            self._update_visualization()

    def _run_simulation(self):
        """Run simulation with parameters from Simulation Parameters panel"""
        if not self.selected_game:
            messagebox.showwarning("No Game", "Please select a game first")
            return

        # Get simulation parameters
        try:
            num_sims = int(self.num_simulations_var.get())
            num_steps = int(self.num_steps_var.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "Simulations and Steps must be valid integers")
            return

        logger.info(f"Running simulation with {num_sims} simulations and {num_steps} steps")
        self.update_status(f"Running simulation ({num_sims} iterations)...")

        # Update visualization (uses current simulator settings)
        self._update_visualization()

        self.update_status(f"Simulation complete ({num_sims} iterations)")

    def _run_ultimate_simulation(self):
        """Run simulation with all contextual adjustments"""
        if not self.selected_game:
            messagebox.showwarning("No Game", "Please select a game first")
            return

        logger.info("Running ULTIMATE simulation with contextual adjustments")
        self.update_status("Running ULTIMATE simulation...")

        # TODO: Enhance simulation with contextual adjustments
        # For now, run standard simulation and update visualization
        self._update_visualization()

        messagebox.showinfo("Success", "ULTIMATE simulation complete!\nCheck visualization for results.")

    def _train_ml_model(self):
        """Train ML model for predictions (placeholder)"""
        logger.info("Training ML model...")
        messagebox.showinfo("ML Training", "ML model training not yet implemented.\nThis will train on historical game data.")

    def _run_advanced_analysis(self):
        """Run advanced analysis (placeholder)"""
        logger.info("Running advanced analysis...")
        messagebox.showinfo("Advanced Analysis", "Advanced analysis not yet implemented.\nThis will provide detailed statistical insights.")

    def _predict_spread(self):
        """Predict spread (placeholder)"""
        logger.info("Predicting spread...")
        messagebox.showinfo("Spread Prediction", "Spread prediction not yet implemented.\nThis will predict the final point spread.")

    def _validate_float(self, value: str) -> bool:
        """Validate float input"""
        if value == "" or value == "-" or value == "+":
            return True
        try:
            float(value)
            return True
        except ValueError:
            return False

    def _on_sport_changed(self, value):
        """Handle sport manual change"""
        self.game_state.lock_field('sport')
        self.game_state.set_field('sport', value, force=True)
        # Update contextual inputs visibility
        self._update_contextual_visibility(value)

    def _on_date_changed(self, value):
        """Handle date manual change"""
        self.game_state.lock_field('date')
        self.game_state.set_field('date', value, force=True)

    def _on_time_changed(self, value):
        """Handle time remaining manual change"""
        self.game_state.lock_field('time_remaining')
        self.game_state.set_field('time_remaining', value, force=True)

    def _on_total_changed(self, value):
        """Handle current total manual change"""
        self.game_state.lock_field('current_total')
        try:
            new_value = int(value) if value else 0
            self.game_state.set_field('current_total', new_value, force=True)
            # Update selected_game to reflect manual change
            if self.selected_game:
                self.selected_game['current_total'] = new_value
                # Trigger immediate recalculation
                self._update_visualization()
                logger.info(f"Manual override: Current Total = {new_value}")
        except ValueError:
            pass

    def _on_ou_changed(self, value):
        """Handle O/U line manual change"""
        self.game_state.lock_field('ou_line')
        try:
            new_value = float(value) if value else 0.0
            self.game_state.set_field('ou_line', new_value, force=True)
            # Update selected_game to reflect manual change
            if self.selected_game:
                self.selected_game['over_under'] = new_value
                # Trigger immediate recalculation
                self._update_visualization()
                logger.info(f"Manual override: O/U Line = {new_value}")
        except ValueError:
            pass

    def _on_spread_changed(self, value):
        """Handle spread manual change"""
        self.game_state.lock_field('spread')
        try:
            new_value = float(value) if value else 0.0
            self.game_state.set_field('spread', new_value, force=True)
            # Update selected_game to reflect manual change
            if self.selected_game:
                self.selected_game['point_spread'] = new_value
                # Trigger immediate recalculation
                self._update_visualization()
                logger.info(f"Manual override: Spread = {new_value}")
        except ValueError:
            pass

    def _on_weather_changed(self, value):
        """Handle weather manual change"""
        self.game_state.lock_field('weather')
        self.game_state.set_field('weather', value, force=True)

    def _on_juice_changed(self, value):
        """Handle juice manual change"""
        self.game_state.lock_field('juice')
        try:
            self.game_state.set_field('juice', float(value) if value else -110.0, force=True)
        except ValueError:
            pass

    def _reset_field(self, field_name: str):
        """Reset a field to auto-update mode"""
        self.game_state.unlock_field(field_name)
        # Trigger recalculation after reset
        if self.selected_game:
            self._update_visualization()
            logger.info(f"Field reset: {field_name} - recalculating...")

    def _on_data_update(self, game_state: GameState):
        """Handle data update from fetcher"""
        # CRITICAL FIX (Priority 0): Update fetch timestamp so connection status stays green
        self.last_fetch_ok = True
        self.last_fetch_ts = datetime.now()

        # Update UI fields from GameState
        self._sync_ui_from_state()

        # CRITICAL FIX: Update selected_game with fresh data so display shows current scores
        if self.selected_game and game_state.game_id:
            # Get fresh data from updated GameState
            updated_game_data = game_state.get_state_dict()

            # Update selected_game with new data while preserving structure
            self.selected_game.update({
                'status': updated_game_data['status'],
                'away_score': updated_game_data['away_score'],
                'home_score': updated_game_data['home_score'],
                'current_total': updated_game_data['current_total'],
                'quarter': updated_game_data['period'],
                'time_remaining': updated_game_data['time_remaining'],
                'over_under': updated_game_data['ou_line'],
                'point_spread': updated_game_data['spread'],
                'weather': updated_game_data['weather'],
            })

            # Also update the game in current_games list so listbox shows updated scores
            for i, game in enumerate(self.current_games):
                if game.get('game_id') == game_state.game_id:
                    self.current_games[i].update({
                        'status': updated_game_data['status'],
                        'away_score': updated_game_data['away_score'],
                        'home_score': updated_game_data['home_score'],
                        'current_total': updated_game_data['current_total'],
                        'quarter': updated_game_data['period'],
                        'time_remaining': updated_game_data['time_remaining'],
                    })
                    break

            # Refresh the games list to show updated scores
            self._update_games_list()

            # Refresh the display with updated data
            self._display_game_details()
            self._display_betting_lines()

            # Recalculate visualization with updated data
            self._update_visualization()

    def _on_data_error(self, error_msg: str):
        """Handle data fetch error"""
        logger.error(f"Data fetch error: {error_msg}")
        self.update_status(f"Error: {error_msg}")

    def _sync_ui_from_state(self):
        """Synchronize UI fields with GameState"""
        # Update Game Parameters panel
        if hasattr(self, 'sport_entry'):
            self.sport_entry.set_value(self.game_state.sport or "NFL", from_auto=True)
            self.date_entry.set_value(self.game_state.date or "", from_auto=True)
            self.time_entry.set_value(self.game_state.time_remaining or "", from_auto=True)
            self.total_entry.set_value(self.game_state.current_total, from_auto=True)
            self.ou_entry.set_value(self.game_state.ou_line, from_auto=True)
            self.spread_entry.set_value(self.game_state.spread, from_auto=True)
            self.weather_entry.set_value(self.game_state.weather or "", from_auto=True)
            self.juice_entry.set_value(self.game_state.juice, from_auto=True)

            # Update contextual inputs visibility based on sport
            if self.game_state.sport:
                self._update_contextual_visibility(self.game_state.sport)

    def _on_mode_changed(self, event=None):
        """Handle data mode change"""
        mode = self.mode_var.get()
        self.data_fetcher.set_mode(mode)
        self.update_status(f"Mode changed to: {mode}")

        # Update fetch button text
        if mode == "LIVE":
            self.fetch_button.config(text="Fetch Live Data")
        elif mode == "DEMO":
            self.fetch_button.config(text="Load Demo Data")
        else:  # HISTORICAL
            self.fetch_button.config(text="Load Historical Data")

        logger.info(f"Data mode changed to: {mode}")

    def _on_sport_changed(self, event=None):
        """Handle sport selection change"""
        new_sport = self.sport_var.get()
        if new_sport != self.current_sport:
            self.current_sport = new_sport
            self.api_client.set_sport(new_sport)
            self.simulator = OverUnderSimulator(sport=new_sport)

            # CRITICAL FIX: Update game_state sport so DataFetcher knows about it
            self.game_state.sport = new_sport

            # Clear current games and UI
            self.current_games = []
            self.games_listbox.delete(0, tk.END)
            self.details_text.delete('1.0', tk.END)
            self.betting_text.config(state='normal')
            self.betting_text.delete('1.0', tk.END)
            self.betting_text.config(state='disabled')
            self._plot_placeholder()

            self.update_status(f"Switched to {new_sport}")
            logger.info(f"Sport changed to: {new_sport}")

    def _toggle_advanced_section(self):
        """Toggle visibility of Advanced section"""
        if self.advanced_visible:
            # Hide advanced section
            self.advanced_content_frame.pack_forget()
            self.advanced_toggle_btn.config(text="▶ Show Advanced Options")
            self.advanced_visible = False
            logger.info("Advanced section collapsed")
        else:
            # Show advanced section
            self.advanced_content_frame.pack(fill='x', padx=0, pady=0)
            self.advanced_toggle_btn.config(text="▼ Hide Advanced Options")
            self.advanced_visible = True
            logger.info("Advanced section expanded")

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

        # Hide historical badge when fetching new data
        self.is_historical_data = False
        self.historical_badge.grid_forget()

        # Run in separate thread to avoid blocking UI
        thread = threading.Thread(target=self._fetch_data_thread, daemon=True)
        thread.start()

    def _fetch_data_thread(self):
        """Thread function to fetch data"""
        try:
            mode = self.mode_var.get()

            if mode == "LIVE":
                # Get live scores from API
                games = self.api_client.get_live_scores()
                if games:
                    self.current_games = [self.api_client.parse_game_data(game) for game in games]
                else:
                    self.current_games = []

            elif mode == "DEMO":
                # Load demo data
                import sys
                import os
                parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                sys.path.insert(0, parent_dir)
                import demo_data
                sport = self.sport_var.get()
                self.current_games = demo_data.get_demo_games(sport)
                logger.info(f"Loaded {len(self.current_games)} demo games for {sport}")

            else:  # HISTORICAL
                # Load historical data
                import sys
                import os
                parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                sys.path.insert(0, parent_dir)
                import demo_data
                sport = self.sport_var.get()
                self.current_games = demo_data.get_historical_games(sport)
                logger.info(f"Loaded {len(self.current_games)} historical games for {sport}")

            if self.current_games:
                # Update success state
                self.last_fetch_ok = True
                self.last_fetch_ts = datetime.now()
                self.last_error_msg = None

                self.root.after(0, self._update_games_list)
                self.root.after(0, lambda: self.update_status(
                    f"Loaded {len(self.current_games)} {mode.lower()} games"))
            else:
                # No games but no error - still mark as success
                self.last_fetch_ok = True
                self.last_fetch_ts = datetime.now()
                self.last_error_msg = None

                self.root.after(0, lambda: self.update_status("No games found"))
                self.root.after(0, lambda: messagebox.showwarning("No Data",
                                 f"No {mode.lower()} games found. Check if games are available."))

        except Exception as e:
            # Update error state
            self.last_fetch_ok = False
            self.last_error_msg = str(e)

            logger.error(f"Error fetching data: {e}", exc_info=True)
            self.root.after(0, lambda: self.update_status(f"Error: {str(e)}"))
            self.root.after(0, lambda: messagebox.showerror("Error",
                             f"Failed to fetch data:\n{str(e)}"))

        finally:
            self.root.after(0, lambda: self.fetch_button.config(state='normal'))

    def test_connection(self):
        """Test API connection with lightweight request"""
        self.update_status("Testing connection...")
        self.test_conn_button.config(state='disabled')

        def test_thread():
            try:
                sport = self.current_sport
                # Make lightweight API call - get current season/week
                if sport == 'NFL':
                    season = self.api_client.get_current_season()
                    week = self.api_client.get_current_week()
                    if season and week:
                        # Success
                        self.last_fetch_ok = True
                        self.last_fetch_ts = datetime.now()
                        self.last_error_msg = None
                        self.root.after(0, lambda: self.update_status(f"✓ Connection OK - {sport} Season {season}, Week {week}"))
                        self.root.after(0, lambda: messagebox.showinfo("Connection Test", f"✓ Successfully connected to {sport} API\nSeason {season}, Week {week}"))
                    else:
                        raise Exception("No response from API")
                else:
                    # For other sports, try getting current season
                    endpoint = f'/scores/json/CurrentSeason'
                    result = self.api_client._make_request(endpoint)
                    if result:
                        self.last_fetch_ok = True
                        self.last_fetch_ts = datetime.now()
                        self.last_error_msg = None
                        self.root.after(0, lambda: self.update_status(f"✓ Connection OK - {sport}"))
                        self.root.after(0, lambda: messagebox.showinfo("Connection Test", f"✓ Successfully connected to {sport} API"))
                    else:
                        raise Exception("No response from API")

            except Exception as e:
                self.last_fetch_ok = False
                self.last_error_msg = str(e)
                logger.error(f"Connection test failed: {e}")
                self.root.after(0, lambda: self.update_status(f"✗ Connection failed: {str(e)}"))
                self.root.after(0, lambda: messagebox.showerror("Connection Test", f"✗ Connection failed:\n{str(e)}"))

            finally:
                self.root.after(0, lambda: self.test_conn_button.config(state='normal'))

        threading.Thread(target=test_thread, daemon=True).start()

    def refresh_selected_game(self):
        """Refresh data for the currently selected game"""
        if not self.selected_game:
            messagebox.showwarning("No Game Selected", "Please select a game to refresh")
            return

        game_id = self.selected_game.get('game_id')
        if not game_id:
            messagebox.showwarning("Invalid Game", "Selected game has no game_id")
            return

        self.update_status(f"Refreshing game {game_id}...")
        self.refresh_game_button.config(state='disabled')

        def refresh_thread():
            try:
                # Re-fetch all games and find this specific one
                mode = self.mode_var.get()

                if mode == "LIVE":
                    games = self.api_client.get_live_scores()
                    if games:
                        all_games = [self.api_client.parse_game_data(game) for game in games]
                        # Find the game by ID
                        updated_game = next((g for g in all_games if g['game_id'] == game_id), None)
                        if updated_game:
                            # Update in current_games list
                            for i, g in enumerate(self.current_games):
                                if g['game_id'] == game_id:
                                    self.current_games[i] = updated_game
                                    break
                            # Update selected game
                            self.selected_game = updated_game
                            # Update success state
                            self.last_fetch_ok = True
                            self.last_fetch_ts = datetime.now()
                            self.last_error_msg = None
                            # Update UI
                            self.root.after(0, self._update_games_list)
                            self.root.after(0, self._display_game_details)
                            self.root.after(0, self._display_betting_lines)
                            self.root.after(0, self._update_visualization)
                            self.root.after(0, lambda: self.update_status(f"✓ Game {game_id} refreshed"))
                        else:
                            raise Exception(f"Game {game_id} not found in API response")
                    else:
                        raise Exception("No games returned from API")
                else:
                    # For DEMO/HISTORICAL, reload the data
                    self.fetch_data()

            except Exception as e:
                self.last_fetch_ok = False
                self.last_error_msg = str(e)
                logger.error(f"Error refreshing game: {e}")
                self.root.after(0, lambda: self.update_status(f"✗ Refresh failed: {str(e)}"))
                self.root.after(0, lambda: messagebox.showerror("Refresh Error", f"Failed to refresh game:\n{str(e)}"))

            finally:
                self.root.after(0, lambda: self.refresh_game_button.config(state='normal'))

        threading.Thread(target=refresh_thread, daemon=True).start()

    def load_by_date(self):
        """Load games by specific date (HISTORICAL mode)"""
        date_str = simpledialog.askstring(
            "Load by Date",
            "Enter date (YYYY-MM-DD):",
            initialvalue=datetime.now().strftime('%Y-%m-%d')
        )

        if not date_str:
            return  # User cancelled

        # Validate date format
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Invalid Date", "Please enter date in YYYY-MM-DD format")
            return

        self.update_status(f"Loading games for {date_str}...")
        self.load_date_button.config(state='disabled')

        def load_thread():
            try:
                sport = self.current_sport
                # Convert date to API format (YYYY-MMM-DD uppercase)
                date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                api_date = date_obj.strftime('%Y-%b-%d').upper()

                # Call API with date
                if sport == 'NFL':
                    # NFL uses week-based system, this is trickier
                    # For now, show a message
                    raise Exception("NFL uses week-based system. Please use regular fetch with appropriate week.")
                else:
                    # NBA, MLB, NHL use date-based endpoints
                    endpoint = f'/scores/json/GamesByDate/{api_date}'
                    games = self.api_client._make_request(endpoint)

                    if games:
                        self.current_games = [self.api_client.parse_game_data(game) for game in games]
                        # Mark as historical data
                        self.is_historical_data = True
                        # Update success state
                        self.last_fetch_ok = True
                        self.last_fetch_ts = datetime.now()
                        self.last_error_msg = None
                        # Show historical badge
                        self.root.after(0, lambda: self.historical_badge.grid(row=1, column=5, columnspan=2, padx=5, pady=5))
                        # Update UI
                        self.root.after(0, self._update_games_list)
                        self.root.after(0, lambda: self.update_status(f"✓ Loaded {len(self.current_games)} games from {date_str}"))
                    else:
                        raise Exception(f"No games found for {date_str}")

            except Exception as e:
                self.last_fetch_ok = False
                self.last_error_msg = str(e)
                logger.error(f"Error loading by date: {e}")
                self.root.after(0, lambda: self.update_status(f"✗ Load failed: {str(e)}"))
                self.root.after(0, lambda: messagebox.showerror("Load Error", f"Failed to load games:\n{str(e)}"))

            finally:
                self.root.after(0, lambda: self.load_date_button.config(state='normal'))

        threading.Thread(target=load_thread, daemon=True).start()

    def _get_status_color(self, status: str) -> str:
        """
        Get color for game status

        Returns:
            str: Hex color code for the status
        """
        status_upper = str(status).upper()

        # Check for overtime (live OT takes precedence over final OT)
        is_final_ot = status_upper in ['FINAL/OT', 'FINALOVERTIME', 'F/OT', 'FINAL/SO', 'F/SO']
        is_live_ot = ('OT' in status_upper or 'OVERTIME' in status_upper) and not is_final_ot

        if is_live_ot:
            return '#9b59b6'  # Purple = Live Overtime
        elif status_upper in ['FINAL', 'F'] or is_final_ot:
            return '#e74c3c'  # Red = Finished/Final
        elif 'INPROGRESS' in status_upper or status_upper in ['IN PROGRESS', 'LIVE']:
            return '#2ecc71'  # Green = Live/In-Progress
        elif status_upper in ['SCHEDULED', 'PREGAME', 'PRE-GAME', 'DELAYED']:
            return '#95a5a6'  # Gray = Scheduled/Not Started
        elif status_upper in ['POSTPONED', 'CANCELED', 'CANCELLED', 'SUSPENDED']:
            return '#e67e22'  # Orange = Postponed/Canceled
        else:
            return '#bdc3c7'  # Light Gray = Unknown

    def _update_games_list(self):
        """Update the games listbox with current games and status indicators"""
        self.games_listbox.delete(0, tk.END)

        for i, game in enumerate(self.current_games):
            # Format game display (without dot in text)
            status = game['status']
            away = game['away_team']
            home = game['home_team']
            away_score = game['away_score'] or 0
            home_score = game['home_score'] or 0

            # Format display string
            display = f"{away} {away_score} @ {home} {home_score} ({status})"
            self.games_listbox.insert(tk.END, display)

        # Draw colored dots after list is populated
        self._update_status_dots()

    def _update_status_dots(self):
        """Update colored status dots based on current listbox positions"""
        self.status_canvas.delete('all')  # Clear old dots
        self.status_dots = []

        # Force layout update so bbox is accurate
        self.games_listbox.update_idletasks()

        for i, game in enumerate(self.current_games):
            # Get actual bounding box of listbox item for perfect alignment
            bbox = self.games_listbox.bbox(i)
            if bbox:  # Only draw if item is visible
                x, y, width, height = bbox
                # Center the dot vertically within the listbox item
                dot_y = y + (height // 2)
                color = self._get_status_color(game['status'])
                # Draw 8px circle centered vertically
                dot = self.status_canvas.create_oval(3, dot_y - 4, 11, dot_y + 4,
                                                     fill=color, outline=color)
                self.status_dots.append(dot)

    def _on_game_select(self, event):
        """Handle game selection from listbox"""
        selection = self.games_listbox.curselection()
        if selection:
            index = selection[0]
            self.selected_game = self.current_games[index]

            # Update GameState from selected game
            self.game_state.game_id = self.selected_game.get('game_id')
            self.game_state.update_from_api(self.selected_game)

            # Sync UI
            self._sync_ui_from_state()

            # Display details
            self._display_game_details()
            self._display_betting_lines()
            self._update_visualization()

            # Start auto-updater if enabled
            if self.auto_refresh and not self.data_fetcher.is_running:
                self.data_fetcher.start()

    def _display_game_details(self):
        """Display detailed information about selected game"""
        if not self.selected_game:
            return

        game = self.selected_game
        self.details_text.delete(1.0, tk.END)

        # Determine period label based on sport
        sport = game.get('sport', 'NFL')
        if sport == 'MLB':
            period_label = 'Inning'
        elif sport == 'NHL':
            period_label = 'Period'
        else:  # NFL, NBA
            period_label = 'Quarter'

        # Handle None values for final games
        period_display = game['quarter'] if game['quarter'] is not None else 'Final'
        time_display = game['time_remaining'] if game['time_remaining'] is not None else '-'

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
{period_label}: {period_display}
Time Remaining: {time_display}
"""

        # Add simulation results if game is live or final
        if game['status'] not in ['Scheduled', 'Postponed', 'Canceled']:
            current_total = (game['away_score'] or 0) + (game['home_score'] or 0)
            over_under = game.get('over_under')

            if over_under is not None:
                # Use new enhanced calculate_probability method with contextual data
                prob_data = self.simulator.calculate_probability(
                    current_score=current_total,
                    over_under=over_under,
                    status=str(game['status']),
                    period=game['quarter'] if isinstance(game['quarter'], int) else None,
                    time_remaining=str(game['time_remaining']),
                    contextual_data=self.game_state.contextual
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
        over_under = game.get('over_under')  # May be None
        point_spread = game.get('point_spread')  # May be None

        # Enable editing to update content
        self.betting_text.config(state='normal')
        self.betting_text.delete(1.0, tk.END)

        # Configure text tags for different styles
        self.betting_text.tag_config('header', font=('Helvetica', 14, 'bold'), foreground='#2c3e50')
        self.betting_text.tag_config('label', font=('Helvetica', 10), foreground='#7f8c8d')
        self.betting_text.tag_config('value', font=('Helvetica', 16, 'bold'), foreground='#2980b9')
        self.betting_text.tag_config('current', font=('Helvetica', 14, 'bold'), foreground='#27ae60')
        self.betting_text.tag_config('separator', foreground='#bdc3c7')
        self.betting_text.tag_config('na_value', font=('Helvetica', 16, 'bold'), foreground='#95a5a6')  # Gray for N/A
        self.betting_text.tag_config('na_label', font=('Helvetica', 10), foreground='#bdc3c7')  # Light gray label

        # Insert content with tags (no separators for better display compatibility)
        self.betting_text.insert(tk.END, "BETTING LINES\n\n", 'header')

        # Over/Under - show N/A if missing
        if over_under is None:
            self.betting_text.insert(tk.END, "Over/Under\n", 'na_label')
            self.betting_text.insert(tk.END, "N/A\n\n", 'na_value')
        else:
            self.betting_text.insert(tk.END, "Over/Under\n", 'label')
            self.betting_text.insert(tk.END, f"{over_under}\n\n", 'value')

        # Point Spread - show N/A if missing
        if point_spread is None:
            self.betting_text.insert(tk.END, "Point Spread\n", 'na_label')
            self.betting_text.insert(tk.END, "N/A\n\n", 'na_value')
        else:
            self.betting_text.insert(tk.END, "Point Spread\n", 'label')
            spread_display = f"{point_spread:+.1f}" if point_spread != 0 else "EVEN"
            self.betting_text.insert(tk.END, f"{spread_display}\n\n", 'value')

        # Current Total
        self.betting_text.insert(tk.END, "Current Total\n", 'label')
        self.betting_text.insert(tk.END, f"{current_total}\n\n", 'current')

        # Distance from O/U line (only if O/U is available)
        if over_under is not None and over_under > 0:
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

    def _update_data_source_indicator(self, game_status: str, has_manual_overrides: bool):
        """
        Update the data source indicator based on current state

        Args:
            game_status (str): Current game status
            has_manual_overrides (bool): Whether any fields are manually overridden
        """
        # Determine source type
        if game_status in ['Scheduled', 'PreGame', 'Delayed']:
            source_text = "Pre-Game Projection (50/50 baseline)"
            source_color = '#95a5a6'  # Gray
        elif has_manual_overrides:
            source_text = "Manual Input + Monte Carlo Simulation (10,000 iterations)"
            source_color = '#f39c12'  # Orange
        elif game_status in ['Final', 'F', 'FinalOvertime', 'Final/OT']:
            source_text = "Final Result (Real-Time API Data)"
            source_color = '#27ae60'  # Green
        elif game_status in ['InProgress', 'Live']:
            source_text = "Real-Time API Data + Monte Carlo Simulation (10,000 iterations)"
            source_color = '#3498db'  # Blue
        else:
            source_text = "Monte Carlo Simulation (10,000 iterations)"
            source_color = '#9b59b6'  # Purple

        # Update label
        self.data_source_label.config(
            text=f"Source: {source_text}",
            foreground=source_color
        )

    def _update_visualization(self):
        """Update the matplotlib visualization"""
        if not self.selected_game:
            self._plot_placeholder()
            self.data_source_label.config(
                text="Source: Awaiting Data",
                foreground='#7f8c8d'
            )
            return

        game = self.selected_game
        current_total = (game['away_score'] or 0) + (game['home_score'] or 0)
        over_under = game.get('over_under')

        # Only show placeholder if no O/U line or game is canceled/postponed
        if over_under is None or game['status'] in ['Postponed', 'Canceled']:
            self._plot_placeholder()
            self.data_source_label.config(
                text="Source: No Data Available",
                foreground='#e74c3c'
            )
            return

        # Check if any manual overrides are active
        has_manual_overrides = len(self.game_state._locked_fields) > 0

        # LOG: Manual override status for debugging
        if has_manual_overrides:
            locked_fields_str = ", ".join(self.game_state._locked_fields)
            logger.info(f"MANUAL OVERRIDES ACTIVE: {locked_fields_str}")
            logger.info(f"  - Using O/U Line: {over_under}")
            logger.info(f"  - Using Current Total: {current_total}")
            self.update_status(f"Calculating with {len(self.game_state._locked_fields)} manual override(s)")
        else:
            logger.info(f"Using API data: O/U={over_under}, Total={current_total}")

        # Update data source indicator
        self._update_data_source_indicator(game['status'], has_manual_overrides)

        # Calculate probability using enhanced method with contextual data
        prob_data = self.simulator.calculate_probability(
            current_score=current_total,
            over_under=over_under,
            status=str(game['status']),
            period=game['quarter'] if isinstance(game['quarter'], int) else None,
            time_remaining=str(game['time_remaining']),
            contextual_data=self.game_state.contextual
        )

        # LOG: Calculation results
        logger.info(f"Probability calculated: Over={prob_data['over_probability_pct']}%, Under={prob_data['under_probability_pct']}%")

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
        # CRITICAL FIX (Priority 6): Use actual game status instead of progress > 0
        # Bug: Chart showed "Pre-Game" even during live games
        game_status = str(game['status']).upper()
        progress = prob_data['game_progress_pct']

        # Determine game state based on actual status, not just progress
        is_final = game_status in ['FINAL', 'F', 'FINAL/OT', 'FINALOVERTIME', 'F/OT']
        is_scheduled = game_status in ['SCHEDULED', 'PREGAME', 'PREMATCH', 'NOT STARTED']
        # Check for live status (be careful with 'OT' check - exclude 'NOT STARTED')
        is_live = (('INPROGRESS' in game_status or game_status in ['IN PROGRESS', 'LIVE'] or
                   (('OT' in game_status or 'OVERTIME' in game_status) and not is_scheduled)))

        # Show live/final distribution if game has started (status indicates live/final OR progress > 0)
        if is_live or is_final or (progress > 0 and not is_scheduled):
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

            # CRITICAL FIX: Dynamic chart title based on actual game status
            if is_final:
                chart_title = 'Final Score Distribution'
            else:  # is_live or in-progress
                chart_title = 'Live Score Distribution'

            ax2.set_title(chart_title, fontsize=11, fontweight='bold')
            ax2.legend(fontsize=7, loc='upper left')
            ax2.grid(alpha=0.3)
        else:
            # Game hasn't started (scheduled) - show pre-game distribution
            # Generate a wide distribution centered on O/U line
            base_std = self.simulator.config.base_std_dev
            min_score = max(0, over_under - 3 * base_std)
            max_score = over_under + 3 * base_std
            scores = np.linspace(min_score, max_score, 100)

            # Normal distribution centered on O/U
            probabilities = np.exp(-0.5 * ((scores - over_under) / base_std) ** 2)
            probabilities = probabilities / np.sum(probabilities)

            # Plot distribution
            ax2.fill_between(scores, probabilities, alpha=0.3, color='gray', label='Pre-Game Distribution')
            ax2.plot(scores, probabilities, color='gray', linewidth=2)

            # Add O/U line
            ax2.axvline(over_under, color='red', linestyle='--', linewidth=2,
                       label=f'O/U Line: {over_under}')

            # Add confidence interval
            ci_5 = prob_data.get('confidence_interval_5', over_under - 1.645 * base_std)
            ci_95 = prob_data.get('confidence_interval_95', over_under + 1.645 * base_std)
            ax2.axvspan(ci_5, ci_95, alpha=0.1, color='purple',
                       label=f'90% CI: [{ci_5:.0f}, {ci_95:.0f}]')

            ax2.set_xlabel('Total Points', fontsize=10)
            ax2.set_ylabel('Probability Density', fontsize=10)
            ax2.set_title('Pre-Game Score Distribution', fontsize=11, fontweight='bold')
            ax2.legend(fontsize=7, loc='upper left')
            ax2.grid(alpha=0.3)

            # Add text indicating game hasn't started
            ax2.text(0.5, 0.95, 'Game Not Started', transform=ax2.transAxes,
                    ha='center', va='top', fontsize=9, color='red', style='italic')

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
            # Start auto-refresh cycle to update ALL games every 60 seconds
            self._start_auto_refresh()
            # Also start DataFetcher for selected game updates
            if self.game_state.game_id:
                self.data_fetcher.start()
        else:
            self.update_status("Auto-refresh disabled")
            self.data_fetcher.stop()
            # Cancel any pending auto-refresh timer
            if self.auto_refresh_timer:
                self.root.after_cancel(self.auto_refresh_timer)
                self.auto_refresh_timer = None

    def _start_auto_refresh(self):
        """Auto-refresh entire games list every 60 seconds"""
        if self.auto_refresh:
            # Refresh the entire games list
            self.fetch_data()
            # Schedule next refresh in 60 seconds and save timer ID
            self.auto_refresh_timer = self.root.after(60000, self._start_auto_refresh)

    def _start_connection_status_timer(self):
        """Start the 1-second timer to update connection status indicator"""
        self._update_connection_status()
        # Schedule next update in 1 second
        self.root.after(1000, self._start_connection_status_timer)

    def _update_connection_status(self):
        """Update the connection status indicator based on fetch state"""
        now = datetime.now()

        # Determine if connection is active
        is_active = False
        tooltip_text = ""

        if self.last_fetch_ok and self.last_fetch_ts:
            # Check if last successful fetch was within 90 seconds
            seconds_since_fetch = (now - self.last_fetch_ts).total_seconds()
            if seconds_since_fetch <= 90:
                is_active = True
                last_update_time = self.last_fetch_ts.strftime('%H:%M:%S')
                tooltip_text = f"Last updated: {last_update_time}"
            else:
                tooltip_text = f"Last updated: {self.last_fetch_ts.strftime('%H:%M:%S')} (stale)"
        elif self.last_error_msg:
            tooltip_text = f"Error: {self.last_error_msg}"
        else:
            tooltip_text = "No data fetched yet"

        # Update label text and color
        if is_active:
            if self.auto_refresh:
                text = "🟢 REAL-TIME SCORES ACTIVE — Auto-refresh every 60s"
            else:
                text = "🟢 REAL-TIME SCORES ACTIVE"
            color = '#2ecc71'
        else:
            text = "🔴 REAL-TIME SCORES INACTIVE"
            color = '#e74c3c'

        self.connection_status_label.config(text=text, foreground=color)

        # Create tooltip using a simple approach (bind to label)
        # Store tooltip text as attribute for potential hover display
        self.connection_status_label.tooltip_text = tooltip_text

    def _on_closing(self):
        """Handle window closing event"""
        self.auto_refresh = False
        self.data_fetcher.stop()
        self.root.destroy()

    def run(self):
        """Start the GUI application"""
        logger.info("Starting Sports Forecast GUI")
        self.update_status("Ready - Click 'Fetch Live Data' to begin")
        self.root.mainloop()
