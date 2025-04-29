# pylint: disable=missing-module-docstring
from qgis.PyQt.QtWidgets import (QWidget)
from qgis.PyQt.QtCore import (pyqtSignal)
from qgis.core import Qgis

from FlightPath import FlightEvent


class FlightEventInput(QWidget):
    """A base class for input forms for FlightEvent objects."""
    event_saved = pyqtSignal(FlightEvent)
    event_modified = pyqtSignal(FlightEvent)
    event_input_failed = pyqtSignal(Qgis.MessageLevel, str)
    event_removed = pyqtSignal(FlightEvent)

    def refresh(self):
        """Refresh the form to its initial state."""

    def load_event(self, event: FlightEvent | None = None):
        """Load an existing event into the form for editing, or clear for new event."""

    def save_event(self):
        """Save the current form data back to the event or create a new one."""

    def prefill_event_time_before(self, event: FlightEvent):
        """Prefill the form with the given event."""
        self.refresh()

    def prefill_event_time_after(self, event: FlightEvent):
        """Prefill the form with the given event."""
        self.refresh()

    def __remove_current_event(self):
        # pylint: disable=unused-private-member
        """Remove the currently selected event."""
