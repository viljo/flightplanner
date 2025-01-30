from FlightPath.Widgets.Components.VelocityInput import VelocityInput
from Units import Velocity
from qgis.PyQt.QtGui import (QIntValidator)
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

        self.delta_velocity = VelocityInput(0)

        form_layout.addRow("Start Time:", self.start_time_input)
        form_layout.addRow("End Time:", self.end_time_input)
        form_layout.addRow("Planar direction:", self.planar_direction)
        form_layout.addRow("Elevation direction:", self.elevation_direction)
        form_layout.addRow("Velocity change:", self.delta_velocity)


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

        self.planar_direction.selectionChanged.connect(self.update_elevation_direction)
        self.elevation_direction.selectionChanged.connect(self.update_planar_direction)

        self.delta_velocity.editingFinished.connect(self.update_directions)
        self.delta_velocity.textChanged.connect(self.update_directions)

        self.__clear__()

    def update_directions(self):
        """Enable or disable direction inputs depending on input value."""
        enable_widgets = self.delta_velocity.is_zero()
        self.planar_direction.setEnabled(enable_widgets)
        self.elevation_direction.setEnabled(enable_widgets)

    def update_planar_direction(self, direction: FlightEvent.Direction):
        """Enable or disable the planar direction input based on the selected direction."""
        enable_widgets = direction == FlightEvent.Direction.NONE
        self.planar_direction.setEnabled(enable_widgets)
        self.delta_velocity.setEnabled(enable_widgets)

    def update_elevation_direction(self, direction: FlightEvent.Direction):
        """Enable or disable the elevation direction input based on the selected direction."""
        enable_widgets = direction == FlightEvent.Direction.NONE
        self.elevation_direction.setEnabled(enable_widgets)
        self.delta_velocity.setEnabled(enable_widgets)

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
                self.update_elevation_direction(event.direction)
            elif event.delta_elevation != 0:
                self.update_planar_direction(event.direction)
                self.elevation_direction.set_input(event.delta_elevation, event.direction)
            elif not event.delta_velocity.is_zero():
                self.update_directions()
                self.delta_velocity.set_input(event.delta_velocity)
            self.addon_option.set_addon(event.addon)
            self.save_cancel_layout.set_modify_text()
        else:
            self.__clear__()

    def refresh(self):
        """Refresh the form to its initial state."""
        self.load_event(None)

    def __clear__(self):
        self.start_time_input.setText("0")
        self.end_time_input.setText("0")
        self.active_checkbox.setChecked(True)
        self.active_checkbox.setEnabled(False)

        self.planar_direction.clear()
        self.elevation_direction.clear()
        self.delta_velocity.clear()
        self.save_cancel_layout.clear()
        self.addon_option.clear()

    def save_event(self):
        """Save the current form data back to the event or create a new one."""
        start_time = int(self.start_time_input.text()) if self.start_time_input.text() else 0
        end_time = int(self.end_time_input.text()) if self.end_time_input.text() else 0

        try:
            banking_angle, planar_direction = self.planar_direction.direction()
            addon = FlightEvent.AddOn(*self.addon_option.addon())
            delta_elevation, elevation_direction = self.elevation_direction.direction()
            direction = elevation_direction if elevation_direction != FlightEvent.Direction.NONE else planar_direction
            delta_velocity = self.delta_velocity.velocity()
            new_event = FlightEvent(start_time, end_time, Velocity(1), direction, addon, banking_angle, FlightEvent.Type.BY_DURATION, delta_elevation, delta_velocity)
        except (AssertionError, ValueError) as e:
            super().event_input_failed.emit(Qgis.MessageLevel.Warning, str(e))
            return
        if self.current_event:
            # Update existing event
            self.current_event = new_event
            super().event_modified.emit(self.current_event)
            self.load_event(self.current_event)
        else:
            # Create a new FlightEvent
            super().event_saved.emit(new_event)
            self.__clear__()
