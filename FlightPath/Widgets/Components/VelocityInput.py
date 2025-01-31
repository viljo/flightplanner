from qgis.PyQt.QtGui import QDoubleValidator
from qgis.PyQt.QtWidgets import QLineEdit, QComboBox, QHBoxLayout
from Units.Velocity import Velocity

class VelocityInput(QHBoxLayout):
    """A widget to input velocities"""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.velocity_input = QLineEdit()
        self.velocity_input.setText("100")
        self.velocity_input.setValidator(QDoubleValidator(0,10000, 2))
        self.selection = QComboBox()
        self.selection.addItems([str(v) for v in Velocity.Type])
        self.addWidget(self.velocity_input)
        self.addWidget(self.selection)

    def clear(self):
        """Clear widget state."""
        self.velocity_input.clear()
        self.selection.setCurrentIndex(0)

    def set_input(self, value: Velocity):
        """Set input data."""
        self.velocity_input.setText(f"{value.velocity:.2f}")
        self.selection.setCurrentIndex(Velocity.Type.__index__(value.vtype))

    def velocity(self) -> Velocity:
        """
        Return velocity

        Returns:
            Velocity: the input
        """
        v = self.velocity_input.text()
        if not v:
            raise ValueError("A man needs a velocity")

        return Velocity(float(v), Velocity.Type(self.selection.currentIndex()))
