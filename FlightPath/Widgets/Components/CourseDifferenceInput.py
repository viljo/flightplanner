from dataclasses import dataclass
import json
from qgis.PyQt.QtGui import (QDoubleValidator)
from qgis.PyQt.QtWidgets import (QFormLayout,
                                 QLineEdit,
                                 QRadioButton,
                                 QButtonGroup,
                                 QHBoxLayout
                                 )
from enum import IntEnum
from FlightPath.curve_calculations import get_course_difference_angle, get_aspect_angle


class AngleType(IntEnum):
    ASPECT_ANGLE = 0
    COURSE_DIFFERENCE = 1


@dataclass
class CourseDifference():
    angle: float
    angle_type: AngleType

    def to_dict(self):
        return {
            "angle": self.angle,
            "angle_type": self.angle_type.value
        }

    @staticmethod
    def from_dict(data: dict):
        return CourseDifference(data["angle"], AngleType(data["angle_type"]))

    @staticmethod
    def from_json(data: str):
        return CourseDifference.from_dict(json.loads(data))

    def to_json(self):
        return json.dumps(self.to_dict())


class CourseDifferenceInput(QFormLayout):
    """A form for inputing of side angle or total course difference angle."""

    def __init__(self, parent=None):
        """Initialize the PlanarDirectionInput.

        Args:
            parent: (QWidget | None)
        """

        super().__init__(parent)
        self.aspect_angle = QRadioButton()
        self.course_difference = QRadioButton()

        self.aspect_angle_input = QLineEdit()
        self.aspect_angle_input.setMaxLength(3)
        self.aspect_angle_input.setValidator(QDoubleValidator(-360, 360, 3))
        self.aspect_angle_input.setPlaceholderText("0.0")
        self.aspect_angle_input.setEnabled(False)

        self.course_difference_input = QLineEdit()
        self.course_difference_input.setValidator(
            QDoubleValidator(-360, 360, 3))
        self.course_difference_input.setPlaceholderText("0.0")
        self.course_difference_input.setEnabled(True)

        self.button_group = QButtonGroup()
        self.button_group.addButton(self.aspect_angle)
        self.button_group.addButton(self.course_difference)

        self.aspect_angle_layout = QHBoxLayout()
        self.aspect_angle_layout.setContentsMargins(
            self.aspect_angle.sizeHint().width(), 0, 0, 0)  # Padding for button alignment
        self.aspect_angle_layout.addWidget(self.aspect_angle)
        self.aspect_angle_layout.addWidget(self.aspect_angle_input)

        self.course_difference_layout = QHBoxLayout()
        self.course_difference_layout.setContentsMargins(
            self.course_difference.sizeHint().width(), 0, 0, 0)  # Padding for button alignment
        self.course_difference_layout.addWidget(self.course_difference)
        self.course_difference_layout.addWidget(self.course_difference_input)

        self.button_group.setId(self.aspect_angle, AngleType.ASPECT_ANGLE)
        self.button_group.setId(self.course_difference,
                                AngleType.COURSE_DIFFERENCE)

        self.course_difference.setChecked(True)

        self.button_group.idClicked.connect(self.__update_selected)
        self.addRow("Aspect angle", self.aspect_angle_layout)
        self.addRow("Course difference", self.course_difference_layout)

    def __update_selected(self, id):
        """Callback for addon radio group clicks."""
        course_difference_selected = id != AngleType.ASPECT_ANGLE
        self.course_difference_input.setEnabled(course_difference_selected)
        self.aspect_angle_input.setEnabled(not course_difference_selected)

    def get_course_difference(self) -> CourseDifference:
        """ Returns the tuple [angle_value, angle_type]"""

        def widget_to_float(lineEdit) -> float:
            if lineEdit.text() == "":
                return 0.0
            else:
                return float(lineEdit.text().replace(",", "."))

        buttonId = self.button_group.checkedId()
        if buttonId == AngleType.ASPECT_ANGLE:
            ret = widget_to_float(self.aspect_angle_input)
        else:
            ret = widget_to_float(self.course_difference_input)

        return CourseDifference(ret, AngleType(buttonId))

    def set_input(self, course_difference: CourseDifference | None, side_angle=0):
        if course_difference is None:
            self.clear()
            return
        
        if course_difference.angle_type == AngleType.ASPECT_ANGLE:
            cd = get_course_difference_angle(side_angle=side_angle, aspect_angle=course_difference.angle)
            self.course_difference_input.setText(f"{cd:1.2f}")

        elif course_difference.angle_type == AngleType.COURSE_DIFFERENCE:
            aa = get_aspect_angle(side_angle=side_angle,course_difference=course_difference.angle)
            self.aspect_angle_input.setText(f"{aa:1.2f}")

    def clear(self):
        self.set_input(CourseDifference(0.0, AngleType.ASPECT_ANGLE))
        self.set_input(CourseDifference(0.0, AngleType.COURSE_DIFFERENCE))
        

