"""
Flight Parameter Calculator GUI Application

This module provides a tkinter-based GUI for calculating flight parameters for different maneuvers.
It supports turn maneuvers and free flight calculations with real-time parameter switching
and user input preservation to minimize conversion errors.

Key Features:
- Turn maneuver calculations with primary/secondary parameter pairs
- Free flight calculations (time/distance)
- User input preservation for primary parameters to reduce drift
- Real-time unit conversions
- Parameter switching with geometry preservation
- Swedish language interface for parameter names

Author: Flight Planning System
"""

import tkinter as tk
from tkinter import ttk, messagebox
from flightplanner_ui_example_math import (
    # Data structures
    unit_options,
    secondary_dependencies,
    # Conversion functions
    to_si,
    from_si,
    calculate_all,
    # Physical constants
    V_FLOAT as V,
    G_FLOAT as G,
    # Parameter constants
    PARAM_TIME,
    PARAM_DISTANCE,
    PARAM_COURSE_CHANGE,
    PARAM_NEW_COURSE,
    PARAM_TURN_RADIUS,
    PARAM_ANGULAR_VELOCITY,
    PARAM_BANK_ANGLE,
    PARAM_LOAD_FACTOR
)
from math import atan, cos

# --- Application Constants ---
MANEUVER_TURN = "turn"
MANEUVER_FREE_FLIGHT = "free flight"


class FlightCalculatorApp:
    """
    A GUI application for calculating flight parameters for different maneuvers.
    
    This application preserves user-typed input to provide a more intuitive experience
    and minimize parameter drift during unit conversions and parameter switching.
    
    Attributes:
        root: Main tkinter window
        previous_course_deg: Previous course in degrees for calculations
        primary_unit_old: Previous primary parameter unit for conversion tracking
        secondary_unit_old: Previous secondary parameter unit for conversion tracking
        user_inputs: Dictionary storing raw user input (text, unit) tuples for primary parameters
        calculation_results: Dictionary storing SI values from the last calculation
    """

    def __init__(self, root_window):
        """
        Initialize the Flight Calculator Application.
        
        Args:
            root_window: The main tkinter window
        """
        self.root = root_window
        self.root.title("Flight Parameter Calculator")
        self.root.geometry("900x700")

        # --- State Variables ---
        self.previous_course_deg = 0.0
        self.primary_unit_old = ""
        self.secondary_unit_old = ""
        
        # User input preservation system
        # user_inputs: Stores raw (text, unit) tuples keyed by parameter name
        # Only PRIMARY parameters are stored to preserve user's exact input
        self.user_inputs = {}
        
        # calculation_results: Stores SI values from the last calculation
        # Used for populating secondary parameters and fallback values
        self.calculation_results = {}

        # --- UI Setup ---
        self._create_widgets()
        self._layout_widgets()
        self._bind_events()
        self._initial_ui_state()
        
        # --- Bring window to focus on startup ---
        self._bring_to_focus()

    def _create_widgets(self):
        """Create all the widgets for the application."""
        
        # --- Segment & Maneuver Controls ---
        segment_frame = tk.Frame(self.root)
        tk.Label(segment_frame, text="Segment", font=("Arial", 12, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        self.clear_btn = tk.Button(segment_frame, text="Clear", command=self._clear_all)
        self.clear_btn.pack(side=tk.LEFT, padx=5)
        segment_frame.grid(row=0, column=0, columnspan=6, sticky="w", padx=(10, 5), pady=(5, 0))
        
        # Maneuver selection dropdown
        tk.Label(self.root, text="Maneuver:").grid(row=1, column=0, sticky="w", padx=(10, 5), pady=5)
        self.maneuver_cb = ttk.Combobox(self.root, values=["", MANEUVER_TURN, MANEUVER_FREE_FLIGHT], width=20)

        # --- Placement Controls (for segment insertion) ---
        self.placement_label = tk.Label(self.root, text="Placement:")
        self.placement_cb = ttk.Combobox(self.root, values=["last", "before", "after", "first"], width=10)
        self.seg_no_label = tk.Label(self.root, text="Seg. no:")
        self.seg_no_cb = ttk.Combobox(self.root, values=[str(i) for i in range(-10, 11)], width=5)

        # --- Primary Parameter Controls ---
        # Primary parameter: User-selectable parameter for input
        self.primary_label = tk.Label(self.root, text="Primär parameter:")
        self.primary_cb = ttk.Combobox(self.root, width=25)
        self.primary_val = tk.Entry(self.root, width=10)
        self.primary_unit = ttk.Combobox(self.root, width=10)
        self.primary_widgets = [self.primary_label, self.primary_cb, self.primary_val, self.primary_unit]

        # --- Secondary Parameter Controls ---
        # Secondary parameter: Auto-populated based on primary parameter selection
        self.secondary_label = tk.Label(self.root, text="Sekundär parameter:")
        self.secondary_cb = ttk.Combobox(self.root, values=[""], width=25)
        self.secondary_val = tk.Entry(self.root, width=10)
        self.secondary_unit = ttk.Combobox(self.root, width=10)
        self.secondary_widgets = [self.secondary_label, self.secondary_cb, self.secondary_val, self.secondary_unit]

        # --- Output & Actions ---
        # Results display and segment addition
        self.output_box = tk.Text(self.root, height=12, width=100)
        self.add_segment_btn = tk.Button(self.root, text="Add segment", command=self._add_segment)

        # --- Separator and Modifier Section ---
        separator = tk.Frame(self.root, height=2, bd=1, relief='sunken', bg="#aaaaaa")
        separator.grid(row=6, column=0, columnspan=6, sticky='ew', padx=0, pady=10)
        
        # Modifier controls (future feature)
        tk.Label(self.root, text="Modifier", font=("Arial", 12, "bold")).grid(row=7, column=0, sticky="w", padx=(10, 5))
        tk.Label(self.root, text="Modifier type:").grid(row=8, column=0, sticky="w", padx=(10, 5))
        self.modifier_cb = ttk.Combobox(self.root, values=["", "speed change", "altitude change"], width=20)

    def _layout_widgets(self):
        """Lay out the widgets in the grid layout with left alignment."""
        # Configure grid to not expand columns (keep everything left-aligned)
        for col in range(6):
            self.root.grid_columnconfigure(col, weight=0)
        
        # Main maneuver and placement controls
        self.maneuver_cb.grid(row=1, column=1, sticky="w", padx=(5, 5))
        self.placement_label.grid(row=1, column=2, sticky="w", padx=(5, 5))
        self.placement_cb.grid(row=1, column=3, sticky="w", padx=(5, 5))
        self.seg_no_label.grid(row=1, column=4, sticky="w", padx=(5, 5))
        self.seg_no_cb.grid(row=1, column=5, sticky="w", padx=(5, 5))

        # Primary parameter row
        self.primary_label.grid(row=2, column=0, sticky="w", padx=(10, 5), pady=5)
        self.primary_cb.grid(row=2, column=1, sticky="w", padx=(5, 5), pady=5)
        self.primary_val.grid(row=2, column=2, sticky="w", padx=(5, 5), pady=5)
        self.primary_unit.grid(row=2, column=3, sticky="w", padx=(5, 5), pady=5)

        # Secondary parameter row
        self.secondary_label.grid(row=3, column=0, sticky="w", padx=(10, 5), pady=5)
        self.secondary_cb.grid(row=3, column=1, sticky="w", padx=(5, 5), pady=5)
        self.secondary_val.grid(row=3, column=2, sticky="w", padx=(5, 5), pady=5)
        self.secondary_unit.grid(row=3, column=3, sticky="w", padx=(5, 5), pady=5)

        # Output and action controls
        self.output_box.grid(row=4, column=0, columnspan=6, sticky="nw", padx=(10, 10), pady=10)
        self.add_segment_btn.grid(row=5, column=0, columnspan=6, sticky="w", padx=(10, 5), pady=5)
        
        # Modifier controls
        self.modifier_cb.grid(row=8, column=1, sticky="w", padx=(5, 5))

    def _bind_events(self):
        """Bind widget events to handler methods."""
        # Dropdown selection events
        self.maneuver_cb.bind("<<ComboboxSelected>>", self._on_maneuver_change)
        self.placement_cb.bind("<<ComboboxSelected>>", self._on_placement_change)
        self.modifier_cb.bind("<<ComboboxSelected>>", self._on_modifier_change)

        # Parameter selection events
        self.primary_cb.bind("<<ComboboxSelected>>", self._on_primary_select)
        self.primary_unit.bind("<<ComboboxSelected>>", self._on_unit_change)
        self.secondary_cb.bind("<<ComboboxSelected>>", self._on_secondary_select)
        self.secondary_unit.bind("<<ComboboxSelected>>", self._on_unit_change)

        # User input capture events
        # These capture user typing to preserve exact input values
        self.primary_val.bind("<KeyRelease>", self._capture_user_input)
        self.secondary_val.bind("<KeyRelease>", self._capture_user_input)

    def _initial_ui_state(self):
        """Set the initial visibility and values of widgets."""
        # Set default selections
        self.maneuver_cb.current(0)
        self.placement_cb.current(0)
        self.modifier_cb.current(0)
        
        # Hide parameter widgets initially
        for widget_list in [self.primary_widgets, self.secondary_widgets]:
            for widget in widget_list:
                widget.grid_remove()
                
        # Hide placement controls initially
        self.placement_label.grid_remove()
        self.placement_cb.grid_remove()
        self.seg_no_label.grid_remove()
        self.seg_no_cb.grid_remove()
        
        # Hide results initially
        self._hide_results()

    # --- Event Handlers ---

    def _capture_user_input(self, event):
        """
        Capture user-typed values for PRIMARY parameters only.
        
        This method is crucial for minimizing conversion errors by preserving
        the user's exact input rather than relying on accumulated conversions.
        
        Args:
            event: Tkinter event object containing the widget that triggered the event
        """
        widget = event.widget
        param_key = None
        unit = None
        is_primary = False

        # Determine which parameter was edited
        if widget == self.primary_val:
            param_key = self.primary_cb.get()
            unit = self.primary_unit.get()
            is_primary = True
        elif widget == self.secondary_val:
            # Secondary parameter input is not saved - only triggers calculation
            # This is intentional: secondary parameters use calculated values only
            pass

        # Only save PRIMARY parameter user input to minimize conversion drift
        if param_key and is_primary:
            self.user_inputs[param_key] = (widget.get(), unit)

        # Trigger recalculation with new values
        self._update_and_calculate()

    def _on_maneuver_change(self, event=None):
        """
        Handle maneuver type changes.
        
        A change in maneuver type clears all stored data and resets the interface.
        """
        # Clear all stored data for new maneuver
        self.user_inputs = {}
        self.calculation_results = {}

        maneuver = self.maneuver_cb.get()
        self._reset_primary_fields()
        
        # Populate primary parameter options based on maneuver type
        if maneuver == MANEUVER_FREE_FLIGHT:
            # Free flight only supports time and distance
            self.primary_cb['values'] = [PARAM_TIME, PARAM_DISTANCE]
        elif maneuver == MANEUVER_TURN:
            # Turn maneuver supports all parameters except new course (as primary)
            self.primary_cb['values'] = list(unit_options.keys())
        else:
            self.primary_cb['values'] = []
            
        self._update_ui_visibility()
        self._update_and_calculate()

    def _on_placement_change(self, event=None):
        """Handle placement option changes for segment insertion."""
        if self.placement_cb.get() in ("before", "after"):
            # Show segment number selection for relative placement
            self.seg_no_label.grid()
            self.seg_no_cb.grid()
        else:
            # Hide segment number for absolute placement (first/last)
            self.seg_no_label.grid_remove()
            self.seg_no_cb.grid_remove()

    def _on_primary_select(self, event=None):
        """
        Handle primary parameter selection with smart value population.
        
        This method implements intelligent value population that prioritizes
        user input preservation over calculated values.
        """
        pk = self.primary_cb.get()
        if not pk:
            return

        # Set up units for the selected parameter
        self._populate_unit_combobox(pk, self.primary_unit)
        unit = self.primary_unit.get()

        # --- Smart Value Population Strategy ---
        # Priority: User Input > Calculated Values > Trigger Calculation
        populated = False
        
        # 1. HIGHEST PRIORITY: Check for preserved user input
        if pk in self.user_inputs:
            raw_text, original_unit = self.user_inputs[pk]
            if original_unit == unit:
                # Same unit: use raw text directly (no conversion needed)
                self.primary_val.delete(0, tk.END)
                self.primary_val.insert(0, raw_text)
                populated = True
            else:
                # Different unit: convert from original user input (not accumulated conversions)
                try:
                    val = float(raw_text)
                    si_val = to_si(val, pk, original_unit)
                    new_val = from_si(si_val, pk, unit)
                    self.primary_val.delete(0, tk.END)
                    self.primary_val.insert(0, self._format_for_user_display(new_val))
                    # Update stored user input with new unit but preserve precision intent
                    # Note: Store full precision internally for calculations
                    self.user_inputs[pk] = (f"{new_val:.12f}", unit)
                    populated = True
                except (ValueError, TypeError):
                    pass  # Fall back to calculated value if conversion fails

        # 2. FALLBACK: Use calculated value from previous calculations
        if not populated:
            results = self.calculation_results
            if results and pk in results:
                value = results[pk]
                if value is not None:
                    display_value = from_si(value, pk, unit)
                    formatted_display = self._format_for_user_display(display_value)
                    
                    self.primary_val.delete(0, tk.END)
                    self.primary_val.insert(0, formatted_display)
                    
                    # NOTE: Do NOT store calculated values in user_inputs
                    # Only real user input should be stored to minimize drift
                    populated = True

        # 3. LAST RESORT: Trigger calculation to generate values
        if not populated:
            self._update_and_calculate()
            return

        # --- Secondary Parameter Validation ---
        # Check if current secondary parameter is still valid for the new primary parameter
        current_secondary = self.secondary_cb.get()
        if current_secondary:
            from flightplanner_ui_example_math import secondary_dependencies
            available_secondary = secondary_dependencies.get(pk, [])
            if current_secondary not in available_secondary:
                # Current secondary is invalid, need to select a new one
                if available_secondary:
                    # Auto-select first available secondary parameter
                    new_secondary = available_secondary[0]
                    self.secondary_cb.set(new_secondary)
                    self._populate_unit_combobox(new_secondary, self.secondary_unit)
                    
                    # Populate secondary value from calculation results
                    lookup_key = PARAM_COURSE_CHANGE if new_secondary == PARAM_NEW_COURSE else new_secondary
                    if lookup_key in self.calculation_results:
                        secondary_value = self.calculation_results[lookup_key]
                        secondary_unit = self.secondary_unit.get()
                        secondary_display_value = from_si(secondary_value, new_secondary, secondary_unit)
                        formatted_secondary = self._format_for_user_display(secondary_display_value)
                        
                        self.secondary_val.delete(0, tk.END)
                        self.secondary_val.insert(0, formatted_secondary)

        # Update calculations with new parameter selection
        self._update_and_calculate()

    def _on_secondary_select(self, event=None):
        """
        Handle secondary parameter selection.
        
        Secondary parameters always use calculated values, never user input.
        This ensures consistency with the current geometry.
        """
        new_param_key = self.secondary_cb.get()
        self.secondary_val.delete(0, tk.END)

        # Set up units for the secondary parameter
        self._populate_unit_combobox(new_param_key, self.secondary_unit)
        new_unit = self.secondary_unit.get()
        self.secondary_unit_old = new_unit

        # Populate with calculated value (never user input for secondary parameters)
        lookup_key = PARAM_COURSE_CHANGE if new_param_key == PARAM_NEW_COURSE else new_param_key
        if lookup_key in self.calculation_results:
            si_value = self.calculation_results.get(lookup_key)
            if si_value is not None:
                display_value = from_si(si_value, new_param_key, new_unit)
                formatted_display = self._format_for_user_display(display_value)
                self.secondary_val.insert(0, formatted_display)

        self.root.update_idletasks()
        self._update_and_calculate()

    def _on_unit_change(self, event):
        """
        Handle unit conversion with smart value preservation.
        
        For primary parameters: prioritizes converting from original user input
        For secondary parameters: converts current displayed value
        
        Args:
            event: Tkinter event object containing the unit combobox that changed
        """
        widget = event.widget
        entry_widget, param_key, old_unit = (None, None, None)
        is_primary = False

        # Determine which unit was changed
        if widget == self.primary_unit:
            entry_widget = self.primary_val
            param_key = self.primary_cb.get()
            old_unit = self.primary_unit_old
            self.primary_unit_old = widget.get()
            is_primary = True
        elif widget == self.secondary_unit:
            entry_widget = self.secondary_val
            param_key = self.secondary_cb.get()
            old_unit = self.secondary_unit_old
            self.secondary_unit_old = widget.get()
            is_primary = False
        else:
            return

        new_unit = widget.get()

        # --- Smart Conversion Strategy ---
        if is_primary and param_key in self.user_inputs:
            # PRIMARY PARAMETER: Convert from original user input to minimize drift
            raw_text, original_unit = self.user_inputs[param_key]
            try:
                val = float(raw_text)
                si_val = to_si(val, param_key, original_unit)
                new_val = from_si(si_val, param_key, new_unit)
                entry_widget.delete(0, tk.END)
                entry_widget.insert(0, self._format_for_user_display(new_val))
                # Update user_inputs to preserve the converted value with new unit
                # Note: Store full precision internally for calculations
                self.user_inputs[param_key] = (f"{new_val:.12f}", new_unit)
            except (ValueError, TypeError):
                pass  # Ignore if raw text isn't a number
        else:
            # SECONDARY PARAMETER or no user input: Convert current displayed value
            self._convert_display_value(entry_widget, new_unit, old_unit, param_key)

        self.root.update_idletasks()
        self._update_and_calculate()

    def _on_modifier_change(self, event=None):
        """Handle modifier selection (placeholder for future functionality)."""
        if self.modifier_cb.get():
            messagebox.showinfo("Not Implemented", "Modifier logic is not yet implemented.")
            self.modifier_cb.set("")

    # --- Core Calculation Logic ---

    def _update_and_calculate(self, event=None):
        """
        Central function to validate inputs, run calculations, and update UI.
        
        This is the heart of the application that coordinates all calculations
        and UI updates based on current parameter values.
        """
        # Ensure UI visibility is correct
        self._update_ui_visibility()
        self.root.update_idletasks()

        # Get current parameter values
        maneuver = self.maneuver_cb.get()
        pk = self.primary_cb.get()  # Primary parameter key
        pv = self._try_parse_primary()  # Primary parameter value (with precision preservation)
        sk = self.secondary_cb.get()  # Secondary parameter key
        sv = self._try_parse(self.secondary_val)  # Secondary parameter value

        results = None

        # --- Free Flight Calculations ---
        if maneuver == MANEUVER_FREE_FLIGHT and pk and pv is not None:
            if pk == PARAM_TIME:
                # Calculate distance from time: s = v * t
                t_si = to_si(pv, pk, self.primary_unit.get())
                if t_si is not None:
                    s_si = V * t_si
                    results = {PARAM_TIME: t_si, PARAM_DISTANCE: s_si}
            else:  # pk == PARAM_DISTANCE
                # Calculate time from distance: t = s / v
                s_si = to_si(pv, pk, self.primary_unit.get())
                if s_si is not None:
                    t_si = s_si / V
                    results = {PARAM_TIME: t_si, PARAM_DISTANCE: s_si}

        # --- Turn Maneuver Calculations ---
        elif maneuver == MANEUVER_TURN and pk and pv is not None and sk and sv is not None:
            # Turn maneuver requires BOTH primary and secondary parameters
            
            # Convert input values to SI units
            p_si = to_si(pv, pk, self.primary_unit.get())
            s_si = to_si(sv, sk, self.secondary_unit.get())
            
            # Calculate all flight parameters if we have valid SI values
            if p_si is not None and s_si is not None:
                results = calculate_all(pk, p_si, sk, s_si)

        # --- Update Calculation Results ---
        if results:
            self.calculation_results = {}
            for param, value in results.items():
                if value is not None:  # Only store non-None values
                    self.calculation_results[param] = value
        else:
            # Clear results if calculation conditions are not met
            self.calculation_results = {}

        # Update output display
        self._update_output_box()
        self.root.update_idletasks()

    def _update_output_box(self):
        """
        Update the output box with current calculation results.
        
        Displays all calculated parameters in a consistent order with Swedish names.
        """
        self.output_box.delete("1.0", tk.END)
        
        if not self.calculation_results:
            # Hide output box if no results available
            self.output_box.grid_remove()
            self.add_segment_btn.grid_remove()
            return

        # Define display order and formatting for parameters
        # Format: (param_key, swedish_name, default_unit, decimal_places)
        parameter_order = [
            (PARAM_TIME, "Tid (t)", "s", 2),
            (PARAM_DISTANCE, "Sträcka (s)", "m", 2),
            (PARAM_TURN_RADIUS, "Svängradie (R)", "m", 2),
            (PARAM_ANGULAR_VELOCITY, "Vinkl. hastighet (ω)", "rad/s", 2),
            (PARAM_COURSE_CHANGE, "Kursändring (Δψ)", "deg", 2),
            (PARAM_NEW_COURSE, "Ny kurs (ψ)", "deg", 2),
            (PARAM_BANK_ANGLE, "Bankvinkel (φ)", "deg", 2),
            (PARAM_LOAD_FACTOR, "Belastningsfaktor, upplevd G-kraft (n)", "G", 2)
        ]

        # Display parameters in the defined order
        for param, display_name, default_unit, decimals in parameter_order:
            # Skip new course if we're using course change and vice versa
            if param == PARAM_NEW_COURSE and PARAM_COURSE_CHANGE in self.calculation_results:
                continue
            if param == PARAM_COURSE_CHANGE and PARAM_NEW_COURSE in self.calculation_results:
                continue
                
            if param in self.calculation_results and self.calculation_results[param] is not None:
                value = self.calculation_results[param]
                unit = unit_options.get(param, [default_unit])[0]
                display_value = from_si(value, param, unit)
                if isinstance(display_value, float):
                    display_value = f"{display_value:.{decimals}f}"
                self.output_box.insert(tk.END, f"{display_name}: {display_value} {unit}\n")
        
        # Show the output box and add segment button when results are available
        self.output_box.grid()
        self.add_segment_btn.grid()

    def _update_ui_visibility(self):
        """
        Show or hide widgets based on current selections.
        
        This method manages the dynamic UI that adapts to the selected maneuver type
        and parameter combinations.
        """
        maneuver = self.maneuver_cb.get()
        pk = self.primary_cb.get()
        pv = self._try_parse_primary()

        # --- Placement Controls Visibility ---
        if maneuver in (MANEUVER_TURN, MANEUVER_FREE_FLIGHT):
            self.placement_label.grid()
            self.placement_cb.grid()
        else:
            self.placement_label.grid_remove()
            self.placement_cb.grid_remove()
            self.seg_no_label.grid_remove()
            self.seg_no_cb.grid_remove()

        # --- Primary Parameter Controls Visibility ---
        if maneuver in (MANEUVER_TURN, MANEUVER_FREE_FLIGHT):
            for w in self.primary_widgets: 
                w.grid()
        else:
            for w in self.primary_widgets: 
                w.grid_remove()

        # --- Secondary Parameter Controls Visibility ---
        # IMPORTANT: Only turn maneuver has secondary parameters
        # Free flight calculations use only one parameter
        show_secondary = (maneuver == MANEUVER_TURN and pk and pv is not None)
        
        if show_secondary:
            for w in self.secondary_widgets: 
                w.grid()
            
            # Populate secondary options based on primary parameter
            from flightplanner_ui_example_math import secondary_dependencies
            available_secondary = secondary_dependencies.get(pk, [])
            self.secondary_cb['values'] = available_secondary
            
            # Clear secondary selection if it's not valid for current primary
            current_secondary = self.secondary_cb.get()
            if current_secondary not in available_secondary:
                self.secondary_cb.set("")
                self.secondary_val.delete(0, tk.END)
        else:
            for w in self.secondary_widgets: 
                w.grid_remove()

    def _show_results(self, results):
        """
        Legacy method for displaying calculation results.
        
        Note: This method is kept for compatibility but _update_output_box() 
        is now the primary method for result display.
        
        Args:
            results: Dictionary of calculated parameters in SI units
        """
        self.calculation_results = results
        self.output_box.delete("1.0", tk.END)

        # Parameter display order (legacy format with different precision)
        parameter_order = [
            (PARAM_TIME, "Tid (t)", "s", 3),
            (PARAM_DISTANCE, "Sträcka (s)", "m", 3),
            (PARAM_TURN_RADIUS, "Svängradie (R)", "m", 3),
            (PARAM_ANGULAR_VELOCITY, "Vinkl. hastighet (ω)", "rad/s", 6),
            (PARAM_COURSE_CHANGE, "Kursändring (Δψ)", "deg", 4),
            (PARAM_NEW_COURSE, "Ny kurs (ψ)", "deg", 4),
            (PARAM_BANK_ANGLE, "Bankvinkel (φ)", "deg", 4),
            (PARAM_LOAD_FACTOR, "Belastningsfaktor, upplevd G-kraft (n)", "G", 3)
        ]

        # Display parameters with legacy formatting
        for param, display_name, default_unit, decimals in parameter_order:
            # Skip conflicting course parameters
            if param == PARAM_NEW_COURSE and PARAM_COURSE_CHANGE in results:
                continue
            if param == PARAM_COURSE_CHANGE and PARAM_NEW_COURSE in results:
                continue
                
            if param in results and results[param] is not None:
                unit = unit_options.get(param, [default_unit])[0]
                disp = from_si(results[param], param, unit)
                format_str = f"{{:.{decimals}f}}"
                self.output_box.insert(tk.END, f"{display_name}: {format_str.format(disp)} {unit}\n")

        # Add context information
        info_text = (f"\nSpeed: {V:.3f} m/s and course: {self.previous_course_deg:.4f} deg "
                     f"is given by previous segment and used as a basis for the calculation.\n")
        self.output_box.insert(tk.END, info_text)
        self.output_box.grid()
        self.add_segment_btn.grid()

    def _hide_results(self):
        """Hide the output box without clearing results to preserve state."""
        self.output_box.grid_remove()
        self.add_segment_btn.grid_remove()

    def _add_segment(self):
        """
        Add the calculated segment to a flight plan (placeholder).
        
        This method is a placeholder for future functionality to add
        calculated segments to a complete flight plan.
        """
        if self.calculation_results:
            messagebox.showinfo("Not Implemented", "Adding segments is not yet implemented.")
        else:
            messagebox.showwarning("No Data", "No results to add.")

    # --- Helper Methods ---

    @staticmethod
    def _format_for_user_display(value):
        """
        Format a numeric value for user display with 2 decimal places.
        
        Args:
            value: The numeric value to format
            
        Returns:
            str: The formatted value with 2 decimal places
        """
        if isinstance(value, (int, float)):
            return f"{value:.2f}"
        return str(value)

    def _reset_primary_fields(self):
        """Reset all primary parameter fields to empty state."""
        self.primary_cb.set("")
        self.primary_val.delete(0, tk.END)
        self.primary_unit['values'] = []
        self.primary_unit.set("")
        self.primary_unit_old = ""
        self._reset_secondary_fields()

    def _reset_secondary_fields(self):
        """Reset all secondary parameter fields to empty state."""
        self.secondary_cb['values'] = [""]
        self.secondary_cb.set("")
        self.secondary_val.delete(0, tk.END)
        self.secondary_unit['values'] = []
        self.secondary_unit.set("")
        self.secondary_unit_old = ""

    def _populate_unit_combobox(self, param_key, unit_combobox):
        """
        Populate a unit combobox with appropriate units for a parameter.
        
        Args:
            param_key: The parameter key to get units for
            unit_combobox: The combobox widget to populate
        """
        units = unit_options.get(param_key, [])
        unit_combobox['values'] = units
        if units:
            # Use first unit as default (degrees and deg/s are now first in the lists)
            default_unit = units[0]
            unit_combobox.set(default_unit)

    def _try_parse_primary(self):
        """
        Parse the primary parameter value with precision preservation.
        
        For user-typed input, uses the stored high-precision value.
        For calculated values, parses the displayed value.
        
        Returns:
            float: The parsed value, or None if parsing fails
        """
        param_key = self.primary_cb.get()
        
        # If we have stored user input for this parameter, parse the high-precision stored value
        if param_key in self.user_inputs:
            try:
                stored_text, stored_unit = self.user_inputs[param_key]
                current_unit = self.primary_unit.get()
                
                # If units match, use stored high-precision value
                if stored_unit == current_unit:
                    return float(stored_text)
                else:
                    # Convert from stored unit to current unit with high precision
                    val = float(stored_text)
                    si_val = to_si(val, param_key, stored_unit)
                    return from_si(si_val, param_key, current_unit)
            except (ValueError, TypeError):
                pass  # Fall back to parsing displayed value
        
        # Fall back to parsing the displayed value
        try:
            return float(self.primary_val.get())
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _try_parse(entry_widget):
        """
        Safely parse a float value from an entry widget.
        
        Args:
            entry_widget: The tkinter Entry widget to parse
            
        Returns:
            float: The parsed value, or None if parsing fails
        """
        try:
            return float(entry_widget.get())
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _convert_display_value(entry_widget, new_unit, old_unit, param_key):
        """
        Convert the currently displayed value in an entry widget between units.
        
        Args:
            entry_widget: The Entry widget containing the value to convert
            new_unit: The target unit
            old_unit: The source unit
            param_key: The parameter key for conversion
        """
        if new_unit != old_unit:
            try:
                val = float(entry_widget.get())
                si_val = to_si(val, param_key, old_unit)
                new_val = from_si(si_val, param_key, new_unit)
                entry_widget.delete(0, tk.END)
                entry_widget.insert(0, self._format_for_user_display(new_val))
            except (ValueError, TypeError):
                pass  # Ignore conversion errors if input is not a valid number

    def _clear_all(self):
        """
        Clear all user inputs and calculation results.
        
        This method resets the application to its initial state.
        """
        # Clear all stored data
        self.user_inputs = {}
        self.calculation_results = {}
        
        # Reset maneuver selection
        self.maneuver_cb.set("")
        
        # Reset parameter fields
        self._reset_primary_fields()
        
        # Hide results
        self._hide_results()
        
        # Update UI visibility
        self._update_ui_visibility()
        
        # Reset placement controls
        self.placement_cb.set("last")
        self.seg_no_cb.set("")
        
        # Reset modifier
        self.modifier_cb.set("")

    def _get_unit(self, param_key):
        """
        Get the default unit for a given parameter.
        
        Args:
            param_key: The parameter key
            
        Returns:
            str: The default unit, or empty string if not found
        """
        units = unit_options.get(param_key, [])
        if units:
            return units[0]
        else:
            return ""

    def _bring_to_focus(self):
        """
        Bring the application window to focus on startup.
        
        This ensures the window is visible and has focus when the application starts.
        """
        # Make sure window is visible
        self.root.deiconify()
        
        # Bring window to front and give it focus
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.focus_force()
        
        # Remove topmost attribute after a short delay
        self.root.after(100, lambda: self.root.attributes('-topmost', False))


if __name__ == "__main__":
    root = tk.Tk()
    app = FlightCalculatorApp(root)
    root.mainloop()
