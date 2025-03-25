from qgis.PyQt.QtCore import pyqtSignal, Qt
from qgis.gui import QgsTabWidget, QgsDockWidget
from qgis.core import Qgis
from ..FlightEvent import FlightEvent
from .FlightEventInputs.FlightByDuration import FlightByDuration
from .FlightEventInputs.FlightByLength import FlightByLength


class FlightEventEditor(QgsDockWidget):
    """
    A dockable widget that provides an editor for creating and modifying FlightEvent objects.

    The FlightEventEditor allows the user to view and edit the properties of a FlightEvent,
    including its start time, end time, duration, velocity, heading, direction, and banking angle.
    The widget provides input fields, radio buttons, and a checkbox for setting these properties,
    as well as buttons for saving the changes or canceling the edit.

    The widget emits two signals when the FlightEvent is saved or modified: `event_saved` and `event_modified`,
    which can be used by the main application to handle the changes.
    """
    event_saved = pyqtSignal(FlightEvent)
    event_modified = pyqtSignal(FlightEvent)
    event_removed = pyqtSignal(FlightEvent)
    event_input_failed = pyqtSignal(Qgis.MessageLevel, str)

    def __init__(self, parent=None):
        """Wraps all of the FlightEvent input widgets in a tab widget."""
        super().__init__("Flight Event Editor", parent)
        self.main_widget = QgsTabWidget(self)
        self.main_widget.setElideMode(Qt.ElideRight)
        self.setWidget(self.main_widget)

        self.__flight_by_duration = FlightByDuration()
        self.main_widget.addTab(self.__flight_by_duration, "By duration")
        self.__flight_by_duration.event_saved.connect(self.event_saved)
        self.__flight_by_duration.event_removed.connect(self.event_removed)
        self.__flight_by_duration.event_modified.connect(self.event_modified)
        self.__flight_by_duration.event_input_failed.connect(
            self.event_input_failed)

        self.__flight_by_length = FlightByLength()
        self.main_widget.addTab(self.__flight_by_length, "By length")
        self.__flight_by_length.event_saved.connect(self.event_saved)
        self.__flight_by_length.event_removed.connect(self.event_removed)
        self.__flight_by_length.event_modified.connect(self.event_modified)
        self.__flight_by_length.event_input_failed.connect(
            self.event_input_failed)

    def load_event(self, event: FlightEvent | None = None):
        """
        Load an existing event into the form for editing, or clear for new event.

        Args:
            event (FlightEvent, optional): The event to load. Defaults to None.
        Note:
            - Calls the currect tab's load_event method.
            - Shows the tab used to create the event, based on `event.etype`.
        """
        if not event:
            self.refresh()
            return

        if event.etype == FlightEvent.Type.BY_DURATION:
            self.__flight_by_duration.load_event(event)
            self.main_widget.setCurrentWidget(self.__flight_by_duration)
        elif event.etype == FlightEvent.Type.BY_LENGTH:
            self.__flight_by_length.load_event(event)
            self.main_widget.setCurrentWidget(self.__flight_by_length)

    def prefill_event_time_before(self, event: FlightEvent):
        if not event:
            self.refresh()
            return

        if event.etype == FlightEvent.Type.BY_DURATION:
            self.__flight_by_duration.refresh()
            if event.isT0():
                self.__flight_by_duration.end_time_input.setText(
                    str(event.start_time))
                self.__flight_by_duration.end_time_input.setEnabled(False)
            elif event.isInPositiveTimeDomain():
                self.__flight_by_duration.start_time_input.setText(
                    str(event.start_time))
                self.__flight_by_duration.start_time_input.setEnabled(False)
            else:
                self.__flight_by_duration.end_time_input.setText(
                    str(event.start_time))
                self.__flight_by_duration.end_time_input.setEnabled(False)

            self.main_widget.setCurrentWidget(self.__flight_by_duration)

    def prefill_event_time_after(self, event: FlightEvent):
        if not event:
            self.refresh()
            return

        if event.etype == FlightEvent.Type.BY_DURATION:
            self.__flight_by_duration.refresh()

            if event.isT0():
                self.__flight_by_duration.start_time_input.setText(
                    str(event.end_time))
                self.__flight_by_duration.start_time_input.setEnabled(False)
            elif event.isInPositiveTimeDomain():
                self.__flight_by_duration.start_time_input.setText(
                    str(event.end_time))
                self.__flight_by_duration.start_time_input.setEnabled(False)
            else:
                self.__flight_by_duration.end_time_input.setText(
                    str(event.end_time))
                self.__flight_by_duration.end_time_input.setEnabled(False)

            self.main_widget.setCurrentWidget(self.__flight_by_duration)

        # TODO: Cancel (clear) Enable fields

        # elif event.etype == FlightEvent.Type.BY_LENGTH:
        #     self.__flight_by_length.end_time_input.setText(str(event.start_time))
        #     self.__flight_by_length.end_time_input.setEnable(False)
        #     self.main_widget.setCurrentWidget(self.__flight_by_length)

    def refresh(self):
        """Refresh the form to its initial state."""
        self.main_widget.currentWidget().refresh()
