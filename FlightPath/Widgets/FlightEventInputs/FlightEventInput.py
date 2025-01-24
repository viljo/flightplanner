from qgis.PyQt.QtWidgets import (QWidget)
from FlightPath import FlightEvent

class FlightEventInput(QWidget):
    """A base class for input forms for FlightEvent objects."""
    def refresh(self):
        """Refresh the form to its initial state."""

    def load_event(self, event: FlightEvent | None = None):
        """Load an existing event into the form for editing, or clear for new event."""
    
    def save_event(self):
        """Save the current form data back to the event or create a new one."""
