from qgis.PyQt.QtGui import (QIntValidator)
from qgis.PyQt.QtCore import (Qt, pyqtSignal)
from qgis.PyQt.QtWidgets import (QHBoxLayout, QRadioButton, QFormLayout,
                                 QLineEdit, QButtonGroup, QSpinBox,
                                 QLabel, QWidget)

from FlightPath import FlightEvent


class FlightEventAddonInput(QFormLayout):
    """A form for inputting FlightEvent addons."""

    selectionChanged = pyqtSignal(FlightEvent.AddOn.Option)

    def __init__(self):
        """Initialize the FlightEventAddonInput."""
        super().__init__()
        self.corridor = QRadioButton("Corridor")
        self.sun_feather = QRadioButton("Sun Feather")
        self.no_addon = QRadioButton("No Addon")
        self.delay_turn = QRadioButton("Delay Turn")

        self.button_group = QButtonGroup()
        self.button_group.addButton(self.no_addon)
        self.button_group.addButton(self.corridor)
        self.button_group.addButton(self.sun_feather)
        self.button_group.addButton(self.delay_turn)

        self.button_layout = QHBoxLayout()

        self.button_layout.addWidget(self.no_addon)
        self.button_layout.addWidget(self.corridor)
        self.button_layout.addWidget(self.sun_feather)
        self.button_layout.addWidget(self.delay_turn)

        self.button_group.setId(
            self.no_addon, FlightEvent.AddOn.Option.NONE)
        self.button_group.setId(
            self.corridor, FlightEvent.AddOn.Option.CORRIDOR)
        self.button_group.setId(
            self.sun_feather, FlightEvent.AddOn.Option.SUN_FEATHER)
        self.button_group.setId(
            self.delay_turn, FlightEvent.AddOn.Option.DELAY_TURN)

        self.addon_option_width = QLineEdit()
        self.addon_option_width.setMaxLength(5)
        self.addon_option_width.setValidator(QIntValidator(100, 10000))
        self.addon_option_width.setPlaceholderText("100")
        self.addon_option_width.setText("100")

        self.addon_option_count = QSpinBox()
        self.addon_option_count.setRange(1, 4)
        self.addon_option_count.setValue(1)
        self.addon_option_count.setSingleStep(1)
        self.addon_option_count.setWrapping(True)
        self.addon_option_count.setAlignment(Qt.AlignCenter)

        self.addon_option_layout = QHBoxLayout()
        self.option_width_label = QLabel("Width [m]")
        self.option_count_label = QLabel("Count")
        self.addon_option_layout.addWidget(self.option_width_label)
        self.addon_option_layout.addWidget(self.addon_option_width)
        self.addon_option_layout.addWidget(self.option_count_label)
        self.addon_option_layout.addWidget(self.addon_option_count)

        self.addRow(self.button_layout)
        self.addRow(self.addon_option_layout)

        self.button_group.idClicked.connect(self.__update_addon)

        self.clear()

    def addon(self) -> tuple[FlightEvent.AddOn.Option, int, int]:
        """Return the selected addon option, width, and count."""
        checkedId = self.button_group.checkedId()

        if checkedId == FlightEvent.AddOn.Option.NONE:
            return (
                FlightEvent.AddOn.Option.NONE,
                100,
                1
            )
        width = self.addon_option_width.text()
        if len(width) == 0:
            raise ValueError("Please enter an addon width")
        return (checkedId,
                int(width),
                self.addon_option_count.value()
                )

    def clear(self):
        """Clear internal states."""
        self.button_group.button(
            FlightEvent.AddOn.Option.NONE).click()
        self.addon_option_width.clear()
        self.addon_option_count.setValue(1)
        self.sun_feather.setEnabled(True)
        self.delay_turn.setEnabled(False)

    def set_addon(self, addon: FlightEvent.AddOn):
        """Set the addon option, width, and count."""
        self.button_group.button(addon.option).click()
        self.addon_option_width.setText(str(addon.value))
        self.addon_option_count.setValue(addon.count)

    def set_addon_option_enabled(self, option: FlightEvent.AddOn.Option, enable: bool):
        """ Sets button realated to FlightEvent.AddOn.Option to the bool enable"""
        self.button_group.button(option).setEnabled(enable)

    def __update_addon(self, id):
        """Callback for selection changed event."""
        text_input_enabled = id != FlightEvent.AddOn.Option.NONE
        self.addon_option_count.setEnabled(text_input_enabled)
        self.addon_option_width.setEnabled(text_input_enabled)
        #self.addon_widget.setVisible(text_input_enabled)
        self.addon_option_width.setVisible(text_input_enabled)
        self.option_count_label.setVisible(text_input_enabled)
        self.option_width_label.setVisible(text_input_enabled)
        self.addon_option_count.setVisible(text_input_enabled)
        match id:
            case FlightEvent.AddOn.Option.NONE:
                self.option_width_label.clear()
            case FlightEvent.AddOn.Option.CORRIDOR:
                self.option_width_label.setText("Width [m]")
            case FlightEvent.AddOn.Option.SUN_FEATHER:
                self.option_width_label.setText("Angle [degrees]")
            case FlightEvent.AddOn.Option.DELAY_TURN:
                self.option_width_label.setText("Delay [s]")
        self.selectionChanged.emit(FlightEvent.AddOn.Option(id))
