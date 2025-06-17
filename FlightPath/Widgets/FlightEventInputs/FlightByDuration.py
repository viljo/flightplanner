from qgis.PyQt.QtGui import (QIntValidator)
from qgis.PyQt.QtWidgets import (QFormLayout, QLineEdit, QVBoxLayout)
from qgis.core import Qgis
from Units import Velocity
from FlightPath import FlightEvent
from FlightPath.Widgets.FlightEventInputs.FlightEventInput import FlightEventInput

from FlightPath.Widgets.Components.VelocityInput import VelocityInput
from FlightPath.Widgets.Components.PanelButtons import PanelButtons
from FlightPath.Widgets.Components.ElevationDirectionInput import ElevationDirectionInput
from FlightPath.Widgets.Components.PlanarDirectionInput import PlanarDirectionInput
from FlightPath.Widgets.Components.FlightEventAddonInput import FlightEventAddonInput
from FlightPath.Widgets.Components.EventActiveCheckBox import EventActiveCheckBox

import numpy as np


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
        self.planar_direction = PlanarDirectionInput()
        self.addon_option = FlightEventAddonInput()
        self.elevation_direction = ElevationDirectionInput()

        self.start_time_input.setMaxLength(10)
        self.start_time_input.setValidator(QIntValidator(-1000, 1000))

        self.end_time_input.setMaxLength(10)
        self.end_time_input.setValidator(QIntValidator(-1000, 1000))

        self.delta_velocity = VelocityInput(0)

        form_layout.addRow("Start Time", self.start_time_input)
        form_layout.addRow("End Time", self.end_time_input)
        form_layout.addRow("Planar direction", self.planar_direction)
        form_layout.addRow("Elevation direction", self.elevation_direction)
        form_layout.addRow("Velocity change", self.delta_velocity)

        form_layout.addRow("Addon", self.addon_option)

        layout.addLayout(form_layout)
        # Buttons for saving changes
        self.panel_buttons = PanelButtons()
        self.panel_buttons.accepted.connect(self.save_event)
        self.panel_buttons.removed.connect(self.__remove_current_event)
        self.panel_buttons.cancelled.connect(self.__cancelled)

        layout.addWidget(self.panel_buttons)

        # Initialize event placeholder
        self.current_event = None  # Holds the current event being edited

        self.planar_direction.selectionChanged.connect(
            self.update_elevation_direction)
        self.elevation_direction.selectionChanged.connect(
            self.update_planar_direction)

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
        self.addon_option.clear()  # Reset Addon when direction is changed
        self.addon_option.set_addon_option_enabled(
            FlightEvent.AddOn.Option.DELAY_TURN, not enable_widgets)

    def load_event(self, event: FlightEvent | None = None):
        """Load an existing event into the form for editing, or clear for new event."""
        self.current_event = event
        if event:
            self.start_time_input.setText(str(event.start_time))
            self.start_time_input.setEnabled(True)
            self.end_time_input.setText(str(event.end_time))
            self.end_time_input.setEnabled(True)

            if event.direction != FlightEvent.Direction.NONE:
                self.planar_direction.set_input(
                    event.theta, event.get_course_change(), event.direction, event.turntype)
                self.update_elevation_direction(event.direction)
            elif event.delta_elevation != 0:
                self.update_planar_direction(event.direction)
                self.elevation_direction.set_input(
                    event.delta_elevation, event.direction)
            elif not event.delta_velocity.is_zero():
                self.update_directions()
                self.delta_velocity.set_input(event.delta_velocity)
            self.addon_option.set_addon(event.addon)
            self.panel_buttons.set_update_text()
            self.panel_buttons.set_buttons_visible(
                PanelButtons.Buttons.REMOVE, True)
        else:
            self.__clear__()
            return
        if event.etype != FlightEvent.Type.BY_DURATION:
            return

        if event == self.current_event:
            return

        self.current_event = event
        self.start_time_input.setText(str(event.start_time))
        self.start_time_input.setEnabled(True)
        self.end_time_input.setText(str(event.end_time))
        self.end_time_input.setEnabled(True)

        if event.theta != 0:
            self.planar_direction.set_input(event.theta, event.get_course_change(), event.direction, event.turntype)
            self.update_elevation_direction(event.direction)
        elif event.delta_elevation != 0:
            self.update_planar_direction(event.direction)
            self.elevation_direction.set_input(
                event.delta_elevation, event.direction)
        elif not event.delta_velocity.is_zero():
            self.update_directions()
            self.delta_velocity.set_input(event.delta_velocity)
        self.addon_option.set_addon(event.addon)
        self.panel_buttons.set_update_text()
        self.panel_buttons.set_buttons_visible(
            PanelButtons.Buttons.REMOVE, True)

    def refresh(self):
        """Refresh the form to its initial state."""
        self.__clear__()

    def prefill_event_time_before(self, event: FlightEvent):
        super().prefill_event_time_before(event)
        if event.isT0():
            self.end_time_input.setText(str(event.start_time))
            self.end_time_input.setEnabled(False)
        elif event.isInPositiveTimeDomain():
            self.start_time_input.setText(str(event.start_time))
            self.start_time_input.setEnabled(False)
        else:
            self.end_time_input.setText(str(event.start_time))
            self.end_time_input.setEnabled(False)

    def prefill_event_time_after(self, event: FlightEvent):
        super().prefill_event_time_after(event)
        if event.isT0():
            self.start_time_input.setText(str(event.end_time))
            self.start_time_input.setEnabled(False)
        elif event.isInPositiveTimeDomain():
            self.start_time_input.setText(str(event.end_time))
            self.start_time_input.setEnabled(False)
        else:
            self.end_time_input.setText(str(event.end_time))
            self.end_time_input.setEnabled(False)

    def __cancelled(self):
        """Callback for when cancel button is clicked."""
        self.load_event(None)

    def __clear__(self):
        self.current_event = None
        self.start_time_input.clear()
        self.start_time_input.setEnabled(True)
        self.end_time_input.clear()
        self.end_time_input.setEnabled(True)

        self.planar_direction.clear()
        self.elevation_direction.clear()
        self.delta_velocity.clear()
        self.panel_buttons.clear()
        self.addon_option.clear()

        self.panel_buttons.clear()
        self.panel_buttons.set_buttons_visible(
            PanelButtons.Buttons.REMOVE, False)

    def save_event(self):
        """Save the current form data back to the event or create a new one."""
        start_time = int(self.start_time_input.text()
                         ) if self.start_time_input.text() else 0
        end_time = int(self.end_time_input.text()
                       ) if self.end_time_input.text() else 0

        try:
            banking_angle, planar_direction = self.planar_direction.direction()
            addon = FlightEvent.AddOn(*self.addon_option.addon())
            delta_elevation, elevation_direction = self.elevation_direction.direction()
            direction = elevation_direction if elevation_direction != FlightEvent.Direction.NONE else planar_direction
            delta_velocity = self.delta_velocity.velocity()
            new_event = FlightEvent(start_time=start_time,
                                    end_time=end_time,
                                    velocity=Velocity(1),
                                    direction=direction,
                                    turntype=self.planar_direction.turn_type(),
                                    addon=addon,
                                    theta=np.radians(banking_angle),
                                    etype=FlightEvent.Type.BY_DURATION,
                                    delta_elevation=delta_elevation,
                                    delta_velocity=delta_velocity
                                    )
        except (AssertionError, ValueError) as e:
            super().event_input_failed.emit(Qgis.MessageLevel.Warning, str(e))
            return
        if self.current_event:
            # Update existing event
            self.current_event = new_event
            super().event_modified.emit(self.current_event)
        else:
            # Create a new FlightEvent
            super().event_saved.emit(new_event)
        self.refresh()

    def __remove_current_event(self) -> None:
        """Callback for then remove button is clicked."""
        if self.current_event:
            super().event_removed.emit(self.current_event)
            self.refresh()
