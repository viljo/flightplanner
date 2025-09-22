from Units import UnitBase
from qgis.PyQt.QtGui import QValidator, QDoubleValidator
from qgis.PyQt.QtWidgets import QHBoxLayout, QLineEdit, QComboBox
from qgis.PyQt.QtCore import pyqtSignal, QLocale
from enum import Enum


class ComboInput(QHBoxLayout):
    """
    Base class for a line edit with a combo box attached
    The default unit 

    Requirements:
        cls has an internal enum called Unit
        cls has a constructor (value: float, unit: cls.Unit)
        cls has mappings to and from base unit:
        see: Units/UnitBase.py

    Emits:
        editingFinished when line edit is deselected 
        textChanged when text is changed

    Formatting:
        will format to 2 decimal places via `ComboInput.format_float_with_precision()`

    """

    editingFinished = pyqtSignal()
    textChanged = pyqtSignal(str)

    def __init__(self, cls, value: float = 0, validator: QValidator = QDoubleValidator(), parent=None):
        super().__init__(parent)

        assert issubclass(cls, UnitBase.UnitConvertible)
        assert hasattr(cls, "Unit") and issubclass(cls.Unit, Enum)
        assert hasattr(cls, "_to_base")
        assert hasattr(cls, "_from_base")
        self.current_value = None
        self.cls = cls

        self.value_input = QLineEdit()
        validator.setNotation(QDoubleValidator.StandardNotation)
        lo = QLocale(QLocale.English, QLocale.UnitedStates)
        lo.setNumberOptions(QLocale.RejectGroupSeparator)
        validator.setLocale(lo)
        self.value_input.setValidator(validator)
        self.value_input.setText(str(value))

        self.unit_input = QComboBox()
        self.unit_input.addItems([str(u) for u in cls.Unit])
        self.unit_input.currentIndexChanged.connect(self.__unitChanged)

        self.value_input.editingFinished.connect(self.editingFinished)
        self.value_input.textChanged.connect(self.__valueChanged)
        self.addWidget(self.value_input)
        self.addWidget(self.unit_input)

    @staticmethod
    def format_float_with_precision(value: float) -> str:
        """Format the value to a string with fixed decimal places."""
        return f"{value:.2f}"

    def clear(self):
        """Clear the input."""
        self.value_input.blockSignals(True)
        self.unit_input.blockSignals(True)
        self.value_input.setText("0")
        self.current_value = None
        self.unit_input.setCurrentIndex(0)
        self.value_input.blockSignals(False)
        self.unit_input.blockSignals(False)

    def is_zero(self) -> bool:
        return self.get_value().value == 0

    def get_value(self):
        """Get the distance value."""
        if self.current_value is None:
            input_text = self.value_input.text()
            unit = self.cls.Unit.get_index(self.unit_input.currentIndex())  # nopep8
            value: float = 0.0

            try:
                value = float(input_text)
            except ValueError:
                pass
        else:
            return self.current_value

        return self.cls(value, unit)

    def set_value(self, value):
        """Set input data."""
        self.current_value = value
        self.__set_input_fields(value)

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable widget."""
        self.unit_input.setEnabled(enabled)
        self.value_input.setEnabled(enabled)

    def setEnabled(self, enabled: bool) -> None:
        self.set_enabled(enabled)

    def __set_input_fields(self, value):
        self.unit_input.blockSignals(True)
        self.value_input.blockSignals(True)
        self.value_input.setText(self.format_float_with_precision(value.value))
        self.unit_input.setCurrentText(str(value.unit))
        self.unit_input.blockSignals(False)
        self.value_input.blockSignals(False)

    def __unitChanged(self, index: int):
        """Recalculate the value when the unit changes."""
        new_unit = self.cls.Unit.get_index(index)  # enum member
        if self.current_value is None:
            self.current_value = self.get_value()
            self.current_value.unit = self.cls.Unit.get_index(0)
        base_value = self.current_value.to_base()  # convert to base first
        current_value = self.cls.from_base(base_value, new_unit)
        self.value_input.blockSignals(True)
        self.value_input.setText(self.format_float_with_precision(current_value.value))  # nopep8
        self.value_input.blockSignals(False)

    def __valueChanged(self, text: str):
        """Update current_value when text changes."""
        if not text:
            return
        self.current_value = None
        self.current_value = self.get_value()
        self.textChanged.emit(text)
