"""
Custom UI Widgets for auto-update with manual override
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable
import logging

logger = logging.getLogger(__name__)


class AutoUpdateEntry(ttk.Frame):
    """
    Entry widget with auto-update and manual override support

    Features:
    - Auto-updates from external source
    - Manual edit locks the field
    - Visual indicator for manual mode
    - Reset to live button
    """

    def __init__(self, parent, label: str = "",
                 width: int = 15,
                 on_change: Optional[Callable] = None,
                 on_reset: Optional[Callable] = None,
                 validation: Optional[Callable] = None,
                 **kwargs):
        """
        Initialize auto-update entry

        Args:
            parent: Parent widget
            label (str): Label text
            width (int): Entry width
            on_change (Callable): Called when user edits
            on_reset (Callable): Called when reset clicked
            validation (Callable): Validate input (returns bool)
        """
        super().__init__(parent, **kwargs)

        self.on_change_callback = on_change
        self.on_reset_callback = on_reset
        self.validation_func = validation
        self.is_manual = False
        self.auto_value = None

        # Create widgets
        self._create_widgets(label, width)

    def _create_widgets(self, label: str, width: int):
        """Create internal widgets"""
        # Label
        if label:
            self.label = ttk.Label(self, text=label, width=12, anchor='w')
            self.label.pack(side='left', padx=(0, 5))

        # Entry
        self.var = tk.StringVar()
        self.var.trace_add('write', self._on_user_edit)

        self.entry = ttk.Entry(self, textvariable=self.var, width=width)
        self.entry.pack(side='left', padx=2)

        # Manual indicator badge
        self.badge = ttk.Label(self, text="M", foreground='orange',
                              font=('Helvetica', 8, 'bold'))
        # Badge hidden by default

        # Reset button
        self.reset_btn = ttk.Button(self, text="↻", width=2,
                                    command=self._on_reset_clicked)
        # Button hidden by default

    def _on_user_edit(self, *args):
        """Handle user editing the field"""
        # Validate input if validation function provided
        if self.validation_func:
            try:
                if not self.validation_func(self.var.get()):
                    return  # Invalid input, ignore
            except Exception:
                return

        # Mark as manual
        if not self.is_manual:
            self.set_manual(True)

        # Call callback
        if self.on_change_callback:
            try:
                self.on_change_callback(self.var.get())
            except Exception as e:
                logger.error(f"Error in on_change callback: {e}")

    def _on_reset_clicked(self):
        """Handle reset button click"""
        self.set_manual(False)

        # Restore auto value
        if self.auto_value is not None:
            self.set_value(self.auto_value, from_auto=True)

        # Call callback
        if self.on_reset_callback:
            try:
                self.on_reset_callback()
            except Exception as e:
                logger.error(f"Error in on_reset callback: {e}")

    def set_manual(self, manual: bool):
        """Set manual mode state"""
        self.is_manual = manual

        if manual:
            # Show badge and reset button
            self.badge.pack(side='left', padx=2)
            self.reset_btn.pack(side='left', padx=2)
            self.entry.config(foreground='orange')
        else:
            # Hide badge and reset button
            self.badge.pack_forget()
            self.reset_btn.pack_forget()
            self.entry.config(foreground='black')

    def set_value(self, value: any, from_auto: bool = False):
        """
        Set the entry value

        Args:
            value: Value to set
            from_auto (bool): True if from auto-update (won't trigger manual)
        """
        # Store auto value
        if from_auto:
            self.auto_value = value

        # Don't update if manual and from auto-update
        if self.is_manual and from_auto:
            return

        # Temporarily disable trace to avoid triggering manual mode
        trace_id = self.var.trace_info()[0][1] if self.var.trace_info() else None
        if trace_id:
            self.var.trace_remove('write', trace_id)

        # Set value
        self.var.set(str(value) if value is not None else "")

        # Re-enable trace
        self.var.trace_add('write', self._on_user_edit)

    def get_value(self) -> str:
        """Get current value"""
        return self.var.get()

    def disable(self):
        """Disable the entry"""
        self.entry.config(state='disabled')

    def enable(self):
        """Enable the entry"""
        self.entry.config(state='normal')


class LabeledSlider(ttk.Frame):
    """
    Slider with label and value display

    Used for contextual inputs and accuracy controls
    """

    def __init__(self, parent, label: str = "",
                 from_: float = 0, to: float = 1,
                 resolution: float = 0.1,
                 default: float = 0,
                 on_change: Optional[Callable] = None,
                 **kwargs):
        """
        Initialize labeled slider

        Args:
            parent: Parent widget
            label (str): Label text
            from_ (float): Minimum value
            to (float): Maximum value
            resolution (float): Step size
            default (float): Default value
            on_change (Callable): Called when value changes
        """
        super().__init__(parent, **kwargs)

        self.on_change_callback = on_change
        self.var = tk.DoubleVar(value=default)

        # Label
        self.label = ttk.Label(self, text=label, width=20, anchor='w')
        self.label.pack(side='left', padx=(0, 5))

        # Slider
        self.slider = ttk.Scale(self, from_=from_, to=to,
                               variable=self.var,
                               orient='horizontal',
                               length=150,
                               command=self._on_change)
        self.slider.pack(side='left', padx=5)

        # Value label
        self.value_label = ttk.Label(self, text=f"{default:.2f}", width=6)
        self.value_label.pack(side='left', padx=5)

    def _on_change(self, value):
        """Handle slider change"""
        # Update value label
        self.value_label.config(text=f"{float(value):.2f}")

        # Call callback
        if self.on_change_callback:
            try:
                self.on_change_callback(float(value))
            except Exception as e:
                logger.error(f"Error in slider callback: {e}")

    def get_value(self) -> float:
        """Get current value"""
        return self.var.get()

    def set_value(self, value: float):
        """Set slider value"""
        self.var.set(value)
        self.value_label.config(text=f"{value:.2f}")


class DataSourceBanner(ttk.Frame):
    """
    Banner showing data source mode (Live/Historical/Demo)
    """

    def __init__(self, parent, **kwargs):
        """Initialize data source banner"""
        super().__init__(parent, relief='raised', borderwidth=2, **kwargs)

        self.mode_var = tk.StringVar(value="LIVE")

        # Mode label
        self.mode_label = ttk.Label(self, textvariable=self.mode_var,
                                    font=('Helvetica', 10, 'bold'),
                                    foreground='green')
        self.mode_label.pack(padx=10, pady=5)

        # Color mapping
        self.color_map = {
            'LIVE': 'green',
            'HISTORICAL': 'blue',
            'DEMO': 'orange'
        }

    def set_mode(self, mode: str):
        """
        Set data source mode

        Args:
            mode (str): 'LIVE', 'HISTORICAL', or 'DEMO'
        """
        mode_upper = mode.upper()
        self.mode_var.set(f"Data Source: {mode_upper}")

        # Update color
        color = self.color_map.get(mode_upper, 'black')
        self.mode_label.config(foreground=color)

        # Show/hide banner
        if mode_upper == 'LIVE':
            self.pack_forget()
        else:
            self.pack(fill='x', padx=10, pady=5)


class StatusIndicator(ttk.Frame):
    """
    Status indicator with color and text
    """

    def __init__(self, parent, **kwargs):
        """Initialize status indicator"""
        super().__init__(parent, **kwargs)

        # Canvas for colored circle
        self.canvas = tk.Canvas(self, width=12, height=12,
                               bg=self['background'],
                               highlightthickness=0)
        self.canvas.pack(side='left', padx=5)

        self.circle = self.canvas.create_oval(2, 2, 10, 10, fill='gray')

        # Status text
        self.status_var = tk.StringVar(value="Unknown")
        self.label = ttk.Label(self, textvariable=self.status_var)
        self.label.pack(side='left')

    def set_status(self, text: str, color: str = 'gray'):
        """
        Update status

        Args:
            text (str): Status text
            color (str): Circle color
        """
        self.status_var.set(text)
        self.canvas.itemconfig(self.circle, fill=color)
