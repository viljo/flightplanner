#!/usr/bin/env python3
"""
Flight Parameter Calculator - Convenience Launcher

This is a simple launcher script that imports and runs the main application.
The actual application code is in flightplanner_ui_example_main.py.
"""

if __name__ == "__main__":
    import tkinter as tk
    from flightplanner_ui_example_main import FlightCalculatorApp
    
    root = tk.Tk()
    app = FlightCalculatorApp(root)
    root.mainloop() 