from qgis.PyQt.QtGui import (QIntValidator)
from qgis.PyQt.QtCore import (pyqtSignal)
from qgis.PyQt.QtWidgets import (QFormLayout, QLineEdit, QVBoxLayout, QCheckBox)
from qgis.gui import Qgis
from FlightPath import FlightEvent
from .FlightEventInput import FlightEventInput

from ..Components.SaveCancelBox import SaveCancelBox
from ..Components.ElevationDirectionInput import ElevationDirectionInput
from ..Components.PlanarDirectionInput import PlanarDirectionInput
from ..Components.FlightEventAddonInput import FlightEventAddonInput

class FlightByDuration(FlightEventInput):
    """A form for inputting FlightByDuration by start and end times."""
    event_saved = pyqtSignal(FlightEvent)
    event_modified = pyqtSignal(FlightEvent)
    event_input_failed = pyqtSignal(Qgis.MessageLevel, str)

    def __init__(self, parent=None):
        """
        Initialize the FlightBySI.

        Args:
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)

        layout = QVBoxLayout(self)

        form_layout = QFormLayout()

        # Fields for FlightEvent properties
        self.start_time_input = QLineEdit()
        self.end_time_input = QLineEdit()
        self.active_checkbox = QCheckBox("Active")
        self.planar_direction = PlanarDirectionInput()
        self.addon_option = FlightEventAddonInput()
        self.elevation_direction = ElevationDirectionInput()

        self.start_time_input.setMaxLength(10)
        self.start_time_input.setValidator(QIntValidator(-1000,1000))

        self.end_time_input.setMaxLength(10)
        self.end_time_input.setValidator(QIntValidator(-1000,1000))

        form_layout.addRow("Start Time:", self.start_time_input)
        form_layout.addRow("End Time:", self.end_time_input)
        form_layout.addRow("Planar direction:", self.planar_direction)
        form_layout.addRow("Elevation direction:", self.elevation_direction)

        form_layout.addRow("Addon:", self.addon_option)
        form_layout.addRow("Active:", self.active_checkbox)

        layout.addLayout(form_layout)
        # Buttons for saving changes
        self.save_cancel_layout = SaveCancelBox()
        self.save_cancel_layout.accepted.connect(self.save_event)
        self.save_cancel_layout.cancelled.connect(self.load_event)

        layout.addLayout(self.save_cancel_layout)

        # Initialize event placeholder
        self.current_event = None  # Holds the current event being edited

        self.active_checkbox.stateChanged.connect(self.toggle_event_active)

        self.elevation_direction.selectionChanged.connect(self.update_elevation_direction)
        self.planar_direction.selectionChanged.connect(self.update_planar_direction)

        self.__clear__()

    def update_planar_direction(self, direction: FlightEvent.Direction):
        """Enable or disable the planar direction input based on the selected direction."""
        enable_planar_direction = direction == FlightEvent.Direction.NONE
        self.planar_direction.setEnabled(enable_planar_direction)

    def update_elevation_direction(self, direction: FlightEvent.Direction):
        """Enable or disable the elevation direction input based on the selected direction."""
        enable_elevation_direction = direction == FlightEvent.Direction.NONE
        self.elevation_direction.setEnabled(enable_elevation_direction)

    def toggle_event_active(self):
        """Toggle the active state of the current event."""
        if self.current_event:
            self.current_event.isActive = self.active_checkbox.isChecked()
            self.event_modified.emit(self.current_event)

    def load_event(self, event: FlightEvent | None = None):
        """Load an existing event into the form for editing, or clear for new event."""
        self.current_event = event
        if event:
            self.start_time_input.setText(str(event.start_time))
            self.end_time_input.setText(str(event.end_time))
            self.active_checkbox.setChecked(event.isActive)
            self.active_checkbox.setEnabled(True)

            if event.theta != 0:
                self.planar_direction.set_input(event.theta, event.direction)
            elif event.delta_elevation != 0:
                self.elevation_direction.set_input(event.delta_elevation, event.direction)
            self.addon_option.set_addon(event.addon)
            self.save_cancel_layout.set_modify_text()
        else:
            self.__clear__()

    def refresh(self):
        """Refresh the form to its initial state."""
        self.__clear__()
        self.current_event = None

    def __clear__(self):
        self.start_time_input.setText("0")
        self.end_time_input.setText("0")
        self.active_checkbox.setChecked(True)
        self.active_checkbox.setEnabled(False)

        self.planar_direction.clear()
        self.elevation_direction.clear()
        self.save_cancel_layout.clear()
        self.addon_option.clear()

    def save_event(self):
        """Save the current form data back to the event or create a new one."""
        start_time = int(self.start_time_input.text())
        end_time = int(self.end_time_input.text())

        try:
            banking_angle, planar_direction = self.planar_direction.direction()
            addon = FlightEvent.AddOn(*self.addon_option.addon())
            elevation_change, elevation_direction = self.elevation_direction.direction()
            direction = elevation_direction if elevation_direction != FlightEvent.Direction.NONE else planar_direction
            new_event = FlightEvent(start_time, end_time, 1, direction, addon, banking_angle, FlightEvent.Type.BY_DURATION, elevation_change)
        except (AssertionError, ValueError) as e:
            self.event_input_failed.emit(Qgis.MessageLevel.Warning, str(e))
            return
        if self.current_event:
            # Update existing event
            self.current_event = new_event
            self.event_modified.emit(self.current_event)
            self.load_event(None)  # Clear the form
        else:
            # Create a new FlightEvent
            self.event_saved.emit(new_event)
            self.__clear__()