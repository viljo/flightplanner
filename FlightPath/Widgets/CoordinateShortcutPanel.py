from FlightPath.Widgets.Components.PanelButtons import PanelButtons
from qgis.PyQt.QtWidgets import QFormLayout, QWidget, QDockWidget, QLabel, QComboBox, QLineEdit
from qgis.PyQt.QtCore import pyqtSignal, Qt
from qgis.PyQt.QtGui import QDoubleValidator
from FlightPath.Widgets.Dialogs.CoordinateShortcutsDialog import CoordinateShortcut
from qgis.gui import QgsDockWidget
from qgis.core import QgsPointXY, Qgis


class CoordinateShortcutPanel(QgsDockWidget):

    INPUT_ERROR_EMPTY_XY = "X and Y coordinates must be provided."
    INPUT_ERROR_INVALID_XY = "Coordinates must be valid numbers."
    INPUT_ERROR_EMPTY_NAME = "Name must be provided."

    shortcutSelectionChanged = pyqtSignal(object)
    shortcutsChanged = pyqtSignal(object)
    shortcut_input_failed = pyqtSignal(int, str)
    """
        A panel for coordinate shortcuts.
    
        
    """

    def __init__(self, shortcuts: list[CoordinateShortcut] = [], parent=None):
        """
        Construct a CoordinateShortcutPanel

        Args:
            shortcuts(list[CoordinateShortcut]): An optional list of CoordinateShortcuts to set.
            Defaults to []


        Note:
            When passing a list, the first index is automatically selected
        """
        super().__init__(parent)
        self.setWindowTitle("Coordinate Shortcuts")
        self.shortcuts = shortcuts
        self.setAllowedAreas(
            Qt.LeftDockWidgetArea |
            Qt.RightDockWidgetArea
        )
        self.setFeatures(QDockWidget.DockWidgetMovable)
        self.main_widget = QWidget()
        self.setWidget(self.main_widget)
        layout = QFormLayout()

        self.shortcut_selector = QComboBox()
        layout.addRow("Shortcut", self.shortcut_selector)

        layout.addRow(QLabel("Edit Shortcut"))

        self.name_input = QLineEdit()
        self.name_input.returnPressed.connect(self._on_save_clicked)
        layout.addRow("Name", self.name_input)

        self.coordinate_input_x = QLineEdit()
        self.coordinate_input_x.returnPressed.connect(self._on_save_clicked)
        self.coordinate_input_x.setValidator(QDoubleValidator())
        layout.addRow("X", self.coordinate_input_x)

        self.coordinate_input_y = QLineEdit()
        self.coordinate_input_y.returnPressed.connect(self._on_save_clicked)
        self.coordinate_input_y.setValidator(QDoubleValidator())
        layout.addRow("Y", self.coordinate_input_y)

        self.panel_buttons = PanelButtons()
        layout.addWidget(self.panel_buttons)
        self.main_widget.setLayout(layout)

        self.shortcut_selector.currentIndexChanged.connect(
            self._on_name_changed)
        self.panel_buttons.accepted.connect(self._on_save_clicked)
        self.panel_buttons.cancelled.connect(self.clear)

        self.set_shortcuts(self.shortcuts)
        if self.shortcuts:
            self._on_name_changed(0)
        self.setMinimumWidth(200)

    def set_shortcuts(self, shortcuts: list[CoordinateShortcut]):
        """Set the coordinate shortcuts for the panel.

        Args:
            shortcuts (list[CoordinateShortcut]): The list of coordinate shortcuts.

        Notes:
            Will overwrite unconditionally
        """

        self.shortcuts = shortcuts
        idx = self.shortcut_selector.currentIndex()
        self.shortcut_selector.blockSignals(True)
        self.shortcut_selector.clear()
        for sc in shortcuts:
            self.shortcut_selector.addItem(sc.name)
        self.shortcut_selector.blockSignals(False)
        if shortcuts:
            if idx != -1:
                self.shortcut_selector.setCurrentIndex(idx)
            elif len(shortcuts) == 1:
                self.set_inputs(shortcuts[0])
                self.__enter_modify_state()

        else:
            self.clear()

    def set_inputs(self, coordinateShortcut: CoordinateShortcut):
        """Set the input fields for the given coordinate shortcut.

        Args:
            coordinateShortcut (CoordinateShortcut): The coordinate shortcut to set the inputs for.
        """
        self.name_input.setText(coordinateShortcut.name)
        self.coordinate_input_x.setText(f"{coordinateShortcut.point.x():.5f}")
        self.coordinate_input_y.setText(f"{coordinateShortcut.point.y():.5f}")

    def get_shortcut(self) -> CoordinateShortcut:
        """Get the currently selected coordinate shortcut.

        Returns:
            CoordinateShortcut | None: A coordinate shortcut based on the current inputs
        Raises:
            ValueError if inputs are invalid.
        """
        input_x = self.coordinate_input_x.text()
        input_y = self.coordinate_input_y.text()

        if not input_x or not input_y:
            raise ValueError(self.INPUT_ERROR_EMPTY_XY)
        try:
            x = float(input_x)
            y = float(input_y)
        except ValueError:
            raise ValueError(self.INPUT_ERROR_INVALID_XY)
        name = self.name_input.text()
        if not name:
            raise ValueError(self.INPUT_ERROR_EMPTY_NAME)
        point = QgsPointXY(x, y)
        return CoordinateShortcut(name, point, "EPSG:4326")

    def clear(self):
        """Clear the coordinate shortcuts."""
        self.name_input.clear()
        self.coordinate_input_x.clear()
        self.coordinate_input_y.clear()
        self.shortcut_selector.setCurrentIndex(-1)
        self.panel_buttons.clear()
        self.panel_buttons.set_buttons_visible(
            PanelButtons.Buttons.CANCEL, False)

    def _on_save_clicked(self):
        try:
            new_shortcut = self.get_shortcut()
        except ValueError as e:
            self.shortcut_input_failed.emit(Qgis.MessageLevel.Warning, str(e))
            return

        idx = self.shortcut_selector.currentIndex()
        if 0 <= idx < len(self.shortcuts):
            # Modify existing shortcut
            self.shortcuts[idx] = new_shortcut
            self.shortcut_selector.blockSignals(True)
            self.shortcut_selector.setItemText(idx, new_shortcut.name)
            self.shortcut_selector.blockSignals(False)

        else:
            # Add new shortcut
            self.shortcuts.append(new_shortcut)
            self.set_shortcuts(self.shortcuts)

        self.shortcutsChanged.emit(self.shortcuts)
        self.__enter_modify_state()

    def _on_name_changed(self, index):
        if index < 0 or index >= len(self.shortcuts):
            return
        shortcut = self.shortcuts[index]
        self.name_input.setText(shortcut.name)
        self.coordinate_input_x.setText(f"{shortcut.point.x():.5f}")
        self.coordinate_input_y.setText(f"{shortcut.point.y():.5f}")
        self.shortcutSelectionChanged.emit(shortcut.point)
        self.__enter_modify_state()

    def __enter_modify_state(self):
        self.panel_buttons.set_update_text()
        self.panel_buttons.set_buttons_visible(
            PanelButtons.Buttons.CANCEL, True)
