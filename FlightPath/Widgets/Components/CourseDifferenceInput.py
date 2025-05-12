from dataclasses import dataclass
import numpy as np
from qgis.PyQt.QtGui import (QDoubleValidator)
from qgis.PyQt.QtWidgets import (QFormLayout,
                                 QLineEdit,
                                 QRadioButton,
                                 QButtonGroup,
                                 QHBoxLayout
                                 )
from enum import IntEnum

class AngleType(IntEnum):
        ASPECT_ANGLE = 0
        COURSE_DIFFERENCE = 1


@dataclass
class CourseDifference():
    angle: float
    angle_type: AngleType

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
        self.aspect_angle_input.setEnabled(True)

        self.course_difference_input = QLineEdit()
        self.course_difference_input.setValidator(QDoubleValidator(-360, 360, 3))
        self.course_difference_input.setPlaceholderText("0.0")
        self.course_difference_input.setEnabled(False)

        self.button_group = QButtonGroup()
        self.button_group.addButton(self.aspect_angle)
        self.button_group.addButton(self.course_difference)

        self.aspect_angle_layout = QHBoxLayout()
        self.aspect_angle_layout.setContentsMargins(self.aspect_angle.sizeHint().width(),0,0,0) # Padding for button alignment
        self.aspect_angle_layout.addWidget(self.aspect_angle)
        self.aspect_angle_layout.addWidget(self.aspect_angle_input)

        self.course_difference_layout = QHBoxLayout()
        self.course_difference_layout.setContentsMargins(self.course_difference.sizeHint().width(),0,0,0) # Padding for button alignment
        self.course_difference_layout.addWidget(self.course_difference)
        self.course_difference_layout.addWidget(self.course_difference_input)
        
        self.button_group.setId(self.aspect_angle, AngleType.ASPECT_ANGLE)
        self.button_group.setId(self.course_difference, AngleType.COURSE_DIFFERENCE)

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

        return CourseDifference(ret,AngleType(buttonId))


    def set_input(self, course_difference: CourseDifference | None, side_angle=0):
        if course_difference is None:
            self.clear()
            return
        
        def positive_angle(angle):
            """Takes an angle in degrees (-180,180) and makes it (0,360)"""
            if angle < 0:
                angle += 360
            return angle
        
        if course_difference.angle_type == AngleType.ASPECT_ANGLE:
            self.aspect_angle_input.setText(f"{course_difference.angle:1.2f}")
            # Conversion for later
            # aa = positive_angle(course_difference.angle)
            # sa = abs(side_angle)
            # course_difference_by_angular_sum = 360 - (aa+sa)
            self.course_difference_input.setText(f"{course_difference.angle:1.2f}")

        elif course_difference.angle_type == AngleType.COURSE_DIFFERENCE:
            self.course_difference_input.setText(f"{course_difference.angle:1.2f}")
            # cda = positive_angle(course_difference.angle)
            # sa = abs(side_angle)
            # aspect_angle_by_angular_sum = 360 - (cda+sa)
            self.aspect_angle_input.setText(f"{course_difference.angle:1.2f}")

    def clear(self):
        self.set_input(CourseDifference(0.0, AngleType.COURSE_DIFFERENCE))
        self.set_input(CourseDifference(0.0, AngleType.ASPECT_ANGLE))

