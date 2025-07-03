import math
import numpy as np
from qgis.PyQt.QtGui import (QDoubleValidator)
from qgis.PyQt.QtCore import (pyqtSignal)
from qgis.PyQt.QtWidgets import (QHBoxLayout, QRadioButton, QFormLayout,
                                 QLineEdit, QButtonGroup)
from FlightPath import FlightEvent


class PlanarDirectionInput(QFormLayout):
    """A form for inputting planar direction."""

    selectionChanged = pyqtSignal(FlightEvent.Direction)

    def __init__(self, parent=None):
        """Initialize the PlanarDirectionInput.

        Args:
            parent: (QWidget | None)
        """
        super().__init__(parent)
        self.left_turn = QRadioButton("Left")
        self.right_turn = QRadioButton("Right")
        self.no_turn = QRadioButton("Straight")

        self.banking_angle_option = QRadioButton("Bank angle [deg]")
        self.course_option = QRadioButton("Course Change [deg]")

        self.banking_angle = QLineEdit()
        self.banking_angle.setMaxLength(5)
        self.banking_angle.setValidator(QDoubleValidator(0, 60, 2))
        self.banking_angle.setPlaceholderText("0.0")
        self.banking_angle.setEnabled(False)

        self.course = QLineEdit()
        self.course.setMaxLength(5)
        self.course.setValidator(QDoubleValidator(0, 60, 2))
        self.course.setPlaceholderText("0.0")
        self.course.setEnabled(False)

        self.button_group = QButtonGroup()
        self.button_group.addButton(self.left_turn)
        self.button_group.addButton(self.no_turn)
        self.button_group.addButton(self.right_turn)

        self.button_layout = QHBoxLayout()
        self.button_layout.addWidget(self.left_turn)
        self.button_layout.addWidget(self.no_turn)
        self.button_layout.addWidget(self.right_turn)

        self.button_group.setId(self.left_turn, FlightEvent.Direction.LEFT)
        self.button_group.setId(self.right_turn, FlightEvent.Direction.RIGHT)
        self.button_group.setId(self.no_turn, FlightEvent.Direction.NONE)

        self.angle_button_group = QButtonGroup()
        self.angle_button_group.addButton(self.banking_angle_option)
        self.angle_button_group.addButton(self.course_option)

        self.angle_button_layout = QHBoxLayout()
        self.angle_button_layout.addWidget(self.banking_angle_option)
        self.angle_button_layout.addWidget(self.course_option)

        self.angle_button_group.setId(
            self.banking_angle_option, FlightEvent.TurnType.BANK)
        self.angle_button_group.setId(
            self.course_option, FlightEvent.TurnType.COURSE)

        self.no_turn.setChecked(True)
        self.banking_angle_option.setChecked(True)

        self.button_group.idClicked.connect(self.__update_direction)
        self.angle_button_group.idClicked.connect(self.__update_angle_type)
        self.addRow("Direction", self.button_layout)
        self.addRow(self.banking_angle_option, self.banking_angle)
        self.addRow(self.course_option, self.course)

    def __update_angle_type(self, id):
        turn = self.button_group.checkedId()
        if turn:
            course_enable = id == FlightEvent.TurnType.COURSE
            self.course.setEnabled(course_enable)
            self.banking_angle.setEnabled(not course_enable)
        else:
            self.banking_angle.setEnabled(False)
            self.course.setEnabled(False)

        self.banking_angle_option.setEnabled(turn)
        self.course_option.setEnabled(turn)

    def __update_direction(self, id):
        """Callback for addon radio group clicks."""
        # Disables/enables angle_button_group
        angle_id = self.angle_button_group.checkedId()
        self.__update_angle_type(angle_id)

        turnSelected = id != FlightEvent.Direction.NONE
        if not turnSelected:
            self.banking_angle.clear()
            self.course.clear()
        self.selectionChanged.emit(
            FlightEvent.Direction(id))

    def direction(self) -> tuple[float, FlightEvent.Direction]:
        buttonId = self.button_group.checkedId()
        if buttonId == FlightEvent.Direction.NONE:
            return (
                0,
                FlightEvent.Direction.NONE,
            )
        
        banking_angle = -1

        # Calculate banking angle frome course change
        angle_buttonId = self.angle_button_group.checkedId()
        if angle_buttonId == FlightEvent.TurnType.COURSE:
            if self.course.text() == "":
                banking_angle = 0.0
            else:
                banking_angle = float(self.course.text().replace(",", "."))
        elif angle_buttonId == FlightEvent.TurnType.BANK:
            if self.banking_angle.text() == "":
                banking_angle = 0.0
            else:
                banking_angle = float(self.banking_angle.text().replace(",", "."))

        if banking_angle == -1 or self.banking_angle.text() == "":
            raise ValueError("Please supply a banking angle")
        return (
            banking_angle,
            FlightEvent.Direction(self.button_group.checkedId()),
        )

    def turn_type(self) -> FlightEvent.TurnType:
        return FlightEvent.TurnType(self.angle_button_group.checkedId())

    def set_input(self, bank: float, course_change: float, direction: FlightEvent.Direction, turntype: FlightEvent.TurnType):
        self.button_group.button(direction).click()
        if direction != FlightEvent.Direction.NONE:
            self.banking_angle.setText(f"{math.degrees(bank):1.2f}")
            self.course.setText(f"{math.degrees(course_change):1.2f}")
            if turntype == FlightEvent.TurnType.COURSE:
                self.angle_button_group.button(FlightEvent.TurnType.COURSE).click()
            else:
                self.angle_button_group.button(FlightEvent.TurnType.BANK).click()
        else:
            self.course.setText(f"{0:1.2f}")
            self.banking_angle.setText(f"{0:1.2f}")
            self.angle_button_group.button(FlightEvent.TurnType.BANK).click()

    def clear(self):
        self.banking_angle.setEnabled(False)
        self.setEnabled(True)
        self.set_input(0.0, 0.0, FlightEvent.Direction.NONE,
                       FlightEvent.TurnType.BANK)

    def setEnabled(self, enabled: bool):
        self.left_turn.setEnabled(enabled)
        self.right_turn.setEnabled(enabled)
        self.no_turn.setEnabled(enabled)
