from qgis.PyQt.QtGui import (QIntValidator)
from qgis.PyQt.QtWidgets import (QFormLayout, QLineEdit, QVBoxLayout)
from FlightPath import FlightEvent
from FlightPath.Widgets.Components.VelocityInput import VelocityInput

from FlightPath.Widgets.FlightEventInputs.FlightEventInput import FlightEventInput
from FlightPath.Widgets.Components.PlanarDirectionInput import PlanarDirectionInput
from FlightPath.Widgets.Components.ElevationDirectionInput import ElevationDirectionInput
from FlightPath.Widgets.Components.FlightEventAddonInput import FlightEventAddonInput
from FlightPath.Widgets.Components.PanelButtons import PanelButtons
from FlightPath.Widgets.Components.EventActiveCheckBox import EventActiveCheckBox

class FlightByLength(FlightEventInput):
    """A form for inputting FlightByLength by length and velocity."""

    def __init__(self, parent=None):
        """Initialize the FlightByLength.
        
        Args:
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()

        self.planar_direction = PlanarDirectionInput()
        form_layout.addRow("Planar direction:", self.planar_direction)

        self.elevation_direction = ElevationDirectionInput()
        form_layout.addRow("Elevation direction:", self.elevation_direction)

        self.addon_input = FlightEventAddonInput()

        self.delta_velocity = VelocityInput(0)

        self.length_input = QLineEdit()
        self.length_input.setMaxLength(5)
        self.length_input.setValidator(QIntValidator(1, 10000))
        self.length_input.setPlaceholderText("1000")

        form_layout.addRow("Length [m]:", self.length_input)
        form_layout.addRow("Addon:", self.addon_input)


        layout.addLayout(form_layout)

        self.panel_buttons = PanelButtons()
        self.panel_buttons.save_button.setEnabled(False)
        layout.addLayout(self.panel_buttons)

        self.active_checkbox = EventActiveCheckBox()
        form_layout.addRow("Active:", self.active_checkbox)

        self.active_checkbox.stateChanged.connect(self.toggle_event_active)

        self.panel_buttons.accepted.connect(self.save_event)
        self.panel_buttons.removed.connect(self.__remove_current_event)
        self.panel_buttons.cancelled.connect(self.__cancelled)

        self.current_event = None

    def toggle_event_active(self, state):
        #pylint: disable=unused-argument
        """Toggle the active state of the event."""
        if self.current_event:
            self.current_event.isActive = self.active_checkbox.isChecked()
            self.event_modified.emit(self.current_event)

    def __cancelled(self):
        """Callback for when cancel button is clicked."""
        self.load_event(None)

    def __clear__(self):
        self.planar_direction.clear()
        self.elevation_direction.clear()
        self.panel_buttons.clear()
        self.addon_input.clear()
        self.length_input.clear()
        self.delta_velocity.clear()

    def refresh(self):
        """Refresh the form to its initial state."""
        self.__clear__()

    def load_event(self, event: FlightEvent | None = None):
        """Load an existing event into the form for editing, or clear for new event."""
        if not event:
            self.__clear__()
            return
        if event.etype != FlightEvent.Type.BY_LENGTH:
            return
        self.planar_direction.set_input(event.theta, event.direction)
        self.length_input.setText(str(event.length()))
        self.current_event = event

        super().load_event()

    def save_event(self):
        try:
            # planar_angle, planar_direction = self.planar_direction.direction()
            # length = int(self.length_input.text().replace('.',','))
            # addon = FlightEvent.AddOn(*self.addon_input.addon())
            print("Add event by duration is not yet implemeted")
            # super().event_saved(FlightEvent(0, 1, 1, planar_direction, addon, planar_angle))
        except (AssertionError, ValueError) as e:
            super().event_input_failed.emit(str(e))
        self.__clear__()
        super().save_event()

    def __remove_current_event(self):
        """Overrides base class implementation."""
        if self.current_event:
            super().event_removed.emit(self.current_event)
            self.refresh()
