from qgis.PyQt.QtGui import (QIntValidator)
from qgis.PyQt.QtCore import (pyqtSignal)
from qgis.PyQt.QtWidgets import (QFormLayout, QLineEdit, QVBoxLayout)
from qgis.gui import Qgis
from FlightPath import FlightEvent
from .FlightEventInput import FlightEventInput
from ..Components.PlanarDirectionInput import PlanarDirectionInput
from ..Components.ElevationDirectionInput import ElevationDirectionInput
from ..Components.FlightEventAddonInput import FlightEventAddonInput
from ..Components.SaveCancelBox import SaveCancelBox

class FlightByLength(FlightEventInput):
    """A form for inputting FlightByLength by length and velocity."""
    event_saved = pyqtSignal(FlightEvent)
    event_modified = pyqtSignal(FlightEvent)
    event_input_failed = pyqtSignal(Qgis.MessageLevel, str)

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

        self.length_input = QLineEdit()
        self.length_input.setMaxLength(5)
        self.length_input.setValidator(QIntValidator(1, 10000))
        self.length_input.setPlaceholderText("1000")

        form_layout.addRow("Length [m]:", self.length_input)
        form_layout.addRow("Addon:", self.addon_input)

        layout.addLayout(form_layout)

        self.save_cancel_box = SaveCancelBox()
        self.save_cancel_box.save_button.setEnabled(False)
        layout.addLayout(self.save_cancel_box)

        self.save_cancel_box.accepted.connect(self.save_event)
        self.save_cancel_box.cancelled.connect(self.__clear__)

    def __clear__(self):
        self.planar_direction.clear()
        self.elevation_direction.clear()
        self.save_cancel_box.clear()
        self.addon_input.clear()
        self.length_input.clear()
    
    def refresh(self):
        """Refresh the form to its initial state."""
        self.__clear__()
    
    def load_event(self, event: FlightEvent | None = None):
        """Load an existing event into the form for editing, or clear for new event."""
        if not event:
            return
        if event.etype != FlightEvent.Type.BY_LENGTH:
            return
        self.planar_direction.set_input(event.theta, event.direction)
        self.length_input.setText(str(event.length()))
        super().load_event()
    
    def save_event(self):
        try:
            # planar_angle, planar_direction = self.planar_direction.direction()
            # length = int(self.length_input.text().replace('.',','))
            # addon = FlightEvent.AddOn(*self.addon_input.addon())
            print("Add event by duration is not yet implemeted")
            # self.event_saved(FlightEvent(0, 1, 1, planar_direction, addon, planar_angle))
        except (AssertionError, ValueError) as e:
            self.event_input_failed.emit(str(e))
        self.__clear__()
        super().save_event()
