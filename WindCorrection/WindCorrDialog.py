from qgis.PyQt.QtWidgets import QLabel, QDialog, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QPushButton, QMessageBox, QComboBox, QLineEdit, QStyledItemDelegate
from qgis.PyQt.QtGui import QDoubleValidator
from qgis.core import QgsProject
from Units.Velocity import Velocity
from Units.Distance import Distance
from FlightPath.Widgets.Components.VelocityInput import VelocityInput
import json
import numpy as np
from enum import Enum
from ProjectConfig import ProjectConfig


class TableNumericDelegate(QStyledItemDelegate):
    """Delegate to make QTableWidget cells accept only numeric input."""

    def createEditor(self, parent, option, index):
        """
        Create a numeric editor for table cells.
        """
        editor = QLineEdit(parent)
        # Setting up a validator to only allow numbers (decimals allowed)
        validator = QDoubleValidator()  # For integers, change to QIntValidator()
        validator.setNotation(QDoubleValidator.StandardNotation)
        editor.setValidator(validator)
        return editor


class WindCorrDialog(QDialog):
    """
    Dialog with a table where you can put in wind data.
    """
    def __init__(self, parent):
        """Initialize the WindCorrDialog.

        Args:
            parent: (QWidget | None)
        """
        super().__init__()
        #Set the window title
        self.setWindowTitle("Wind Correction")

        #Create layout
        self.main_layout = QVBoxLayout()

        #Load wind data
        data_json_str, units, data_exists = self._load_wind_data()
        
        #Create table
        self._create_table_widget(data_exists, data_json_str, json.dumps(units))

        self._create_buttons()

        self._create_unit_selection_controls(units, data_exists)

        self.main_layout.addLayout(self.button_layout)

    def _load_wind_data(self):
        """
        Loads wind data and unit settings from the QgsProject.

        Returns:
            Tuple containing:
            - data_json_str (str): JSON string of saved wind data.
            - units (dict): Dictionary of wind data units.
            - data_exists (bool): True if data was successfully loaded, False otherwise.
        """

        project = QgsProject.instance()
        data_json_str, data_exist = project.readEntry("WindCorrection", "wind_data", "")
        units_json_str, units_data_exists = project.readEntry("WindCorrection", "wind_units")
        units = json.loads(units_json_str) if units_data_exists else {"alt_unit": "meters", "speed_unit": "m/s"}
        return data_json_str, units, data_exist
    
    def _create_table_widget(self, data_exists: bool, data_json_str: str, units_json_str: str):
        """
        Creates a table widget where user can put in wind data.
        Args:
            data_exists (bool):A bool indicating if there are data saved that needs to be loaded on to the table.
            data_json_str (str): JSON string containing saved data to be loaded on to the table.
            units_json_str (str): JSON string containing units for data_json_str.
        """
        self.table = QTableWidget()
        if data_exists:     #Table if no previous data
            self._populate_table_with_data(data_json_str, units_json_str)
            self._set_table_header(json.loads(units_json_str)["alt_unit"], json.loads(units_json_str)["speed_unit"])
        else:   #Table if previous data exist
            self._initialize_empty_table()
            self._set_table_header()

        for col in range(self.table.columnCount()):
            self.table.setColumnWidth(col, 120)

        #Add table to layout
        self._add_table_to_layout()

    def _initialize_empty_table(self):
        """
        Initializes an empty table with default column and single row.
        """
        self.table.setColumnCount(3)
        self.table.setRowCount(1)


    def _populate_table_with_data(self, data_json_str: str):
        """
        Fills the table with saved data and performs unit conversions if needed.

        Args:
            data_json_str (str): JSON string containing saved data.
            units_json_str (str): JSON string containing units for the data.
        """

        data = json.loads(data_json_str)

        # Convert data to numpy array for manipulation
        data_arr = np.array([list(sub_dict.values()) for sub_dict in data.values()])
        rows, columns = data_arr.shape

        self.table.setRowCount(rows)
        self.table.setColumnCount(columns)

        #Loop through table and fill in values
        for row in range(rows):
            for column in range(columns):
                item = QTableWidgetItem(data_arr[row, column])
                self.table.setItem(row, column, item)

    def _handle_unit_conversion(self, value: float, column: int, units: dict) -> QTableWidgetItem:
        """
        Performs unit conversion for specific columns.

        Args:
            item (QTableWidgetItem): The cell item containing the data.
            column (int): The column index of the cell.
            units (dict): A dictionary of unit types for conversion.

        Returns:
            QTableWidgetItem: The updated cell item with converted data.
        """

        if column == 0: #Height input
            alt_unit = self.__get_new_altitude_unit(units["alt_unit"])
            altitude_instance = Distance(value)
            new_altitude = altitude_instance.as_unit(alt_unit)
            item = QTableWidgetItem(str(new_altitude))
        elif column == 2: #Windspeed input
            speed_unit = Velocity.Unit.from_string(units["speed_unit"])
            velocity_instance = Velocity(value, Velocity.Unit.MS)
            new_velocity = velocity_instance.as_unit(speed_unit)
            item = QTableWidgetItem(str(new_velocity))
        return item

    def _set_table_header(self, alt_unit: str = str(Distance.Unit.M), speed_unit: str = str(Velocity.Unit.MS)):
        """
        Sets the headers for the table.
        Args:
            alt_unit (str): The unit for altitude. Defaults to meters.
            speed_unit (str): The unit for speed. Defaults to meters per second.
        """

        columns = ['Altitude (' + alt_unit + ')', 'Wind Direction (deg)', 'Wind Speed (' + speed_unit + ')']
        self.table.setHorizontalHeaderLabels(columns)

    def _add_table_to_layout(self):
        """
        Adds the table to the layout and sets it for the widget.
        """

        self.main_layout.addWidget(self.table)
        self.setLayout(self.main_layout)
    
    def _create_buttons(self):
        """
        Creates buttons and their corresponding layout for the dialog.
        """
        self.button_layout = QHBoxLayout()

        # Create "Add row" button
        self._add_button("Add row", self.add_row, self.button_layout)

        # Create "Delete row" button
        self._add_button("Delete row", self.delete_row, self.button_layout)

        # Create "Apply wind correction" button
        self._add_button("Apply wind correction", self.save_data, self.button_layout)


    def _add_button(self, label: str, callback: callable, layout: QHBoxLayout):
        """
        Helper method to create and add a button to a layout.

        Args:
            label (str): The text displayed on the button.
            callback (callable): Function to execute when the button is clicked.
            layout (QHBoxLayout): The layout to which the button will be added.
        """
        button = QPushButton(label)
        button.clicked.connect(callback)
        layout.addWidget(button)

    def _create_unit_selection_controls(self, units: dict, data_exists: bool):
        """
        Creates controls for selecting altitude and speed units.

        Args:
            units (dict): Dictionary containing unit data (altitude and speed units).
            data_exists (bool): Indicates if previous data was successfully loaded.
        """

        #Create layouts
        self.altitude_layout = QHBoxLayout()
        self.speed_layout = QHBoxLayout()

        # Altitude unit controls
        self.altitude_unit_combobox, self.old_altitude_unit = self._add_label_and_combobox(
            "Altitude unit:",
            [str(u) for u in Distance.Unit],
            self.altitude_unit_changed,
            self.altitude_layout,
            "alt_unit",
            units,
            data_exists,
            default_unit=Distance.Unit.M
        )

        # Speed unit controls
        self.speed_unit_combobox, self.old_speed_unit = self._add_label_and_combobox(
            "Speed unit:",
            [str(u) for u in Velocity.Unit if u != Velocity.Unit.MACH],
            self.velocity_unit_changed,
            self.speed_layout,
            "speed_unit",
            units,
            data_exists,
            default_unit=Velocity.Unit.MS
        )

        # Add unit layouts to button layout
        self.button_layout.addLayout(self.altitude_layout)
        self.button_layout.addLayout(self.speed_layout)


    def _add_label_and_combobox(self, label_text: str, items: list, callback: callable,
        layout: QHBoxLayout, unit_key: str, units: dict,
        data_exists: bool, default_unit: str
):
        """
        Helper method to create a label and combobox for unit selection.

        Args:
            label_text (str): Text for the label.
            items (list): List of items to populate the combobox.
            callback (callable): Function to call on combobox value change.
            layout (QHBoxLayout): Layout to add the label and combobox.
            unit_key (str): Unit dictionary key to set default combobox value.
            units (dict): Dictionary containing the unit data.
            data_exists (bool): Indicates if previous data was successfully loaded.
            default_unit (str): Default value for the combobox.
        """

        #Create speed label
        label = QLabel(label_text)
        layout.addWidget(label)

        #Create speed unit combobox
        combobox = QComboBox()
        combobox.addItems(items)
        old_unit = units[unit_key] if data_exists else default_unit
        combobox.setCurrentText(str(old_unit))
        combobox.currentIndexChanged.connect(callback)

        layout.addWidget(combobox)

        return combobox, old_unit

    def add_row(self):
        """
        Adds a new row.
        """
        #Get the current number of rows
        row_count = self.table.rowCount()

        #Insert a new row at the end
        self.table.insertRow(row_count)

    def delete_row(self):
        """
        Deletes the currently selected row.
        """
        # Get the number of selected rows
        selected_rows = self.table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(self, "No Selection", "Please select a row to delete.")
            return

        for index in sorted(selected_rows, reverse=True):  # Reverse the list to avoid shifting issues
            self.table.removeRow(index.row())  # Remove the row at the index

    def clear_contents(self):
        """
        Deletes all rows and inserts a new empty row.
        """
        rows = self.table.rowCount()

        #Remove all rows
        for row in reversed(range(rows)):
            self.table.removeRow(row)

        #Insert new empty row
        self.table.insertRow(0)

    def save_data(self):
        """
        Saves the table data in QgsProject.
        """
        #Get the number of rows and columns
        rows = self.table.rowCount()
        columns = self.table.columnCount()
        data = {}
        units = {}
        
        #Loop to get the items
        for row in range(rows):
            data[row] = {}
            for column in range(columns):
                item = self.table.item(row, column)
                if item is None:
                    data[row][column] = 0
                    continue
                data[row][column] = item.text()

        units["alt_unit"] = self.altitude_unit_combobox.currentText()
        units["speed_unit"] = self.speed_unit_combobox.currentText()

        #Convert data to json string
        data_json_str = json.dumps(data, indent=4)
        units_json_str = json.dumps(units, indent=4)

        #Call on QgsProject singleton instance and save data
        project = QgsProject.instance()
        project.writeEntry("WindCorrection", "wind_data", data_json_str)
        project.writeEntry("WindCorrection", "wind_units", units_json_str)

        #Close the window
        self.close()
        
    def velocity_unit_changed(self, new_index: int):
        """
        Handles unit convertion between velocities.
        Args:
            new_index (int): Index for new unit in speed_unit_combobox.
        """
        new_speed_unit = Velocity.Unit(new_index)
        rows = self.table.rowCount()

        for row in range(rows):
            old_velocity_item = self.table.item(row, 2)
            if old_velocity_item == None:   #If empty item
                continue
            old_velocity = float(old_velocity_item.text())
            old_speed_unit = Velocity.Unit.from_string(self.old_speed_unit) if type(self.old_speed_unit) == str else self.old_speed_unit
            velocity_instance = Velocity(old_velocity, old_speed_unit)
            new_velocity = velocity_instance.as_unit(new_speed_unit)
            old_velocity_item.setText(str(new_velocity))

        self.old_speed_unit = new_speed_unit
        self._set_table_header(alt_unit=self.altitude_unit_combobox.currentText(), speed_unit=str(new_speed_unit))

    def altitude_unit_changed(self, new_index: int):
        """
        Handles unit conversion between altitudes.
        Args:
            new_index (int): Index for new unit in altitude_unit_combobox.
        """
        new_altitude_unit = Distance.Unit(self.altitude_unit_combobox.itemText(new_index))
        rows = self.table.rowCount()

        for row in range(rows):
            old_altitude_item = self.table.item(row, 0)
            if old_altitude_item == None:   #If empty item
                continue
            old_altitude = float(old_altitude_item.text())
            altitude_instance = Distance(old_altitude, self.old_altitude_unit)
            new_altitude = altitude_instance.as_unit(new_altitude_unit)
            old_altitude_item.setText(str(new_altitude))

        self.old_altitude_unit = new_altitude_unit
        self._set_table_header(alt_unit=str(new_altitude_unit), speed_unit=self.speed_unit_combobox.currentText())

    def __get_new_altitude_unit(self, altitude_unit):
        """
        Access the new altitude unit enum.
        Args:
            altitude_unit (str): Index for new unit in the drop-down menu.
        Returns:
            The new altitude unit enum.
        """
        match altitude_unit:
            case str(Distance.Unit.M):
                new_altitude_unit = Distance.Unit.M
            case str(Distance.Unit.FT):
                new_altitude_unit = Distance.Unit.FT
            case str(Distance.Unit.MI):
                new_altitude_unit = Distance.Unit.MI
        return new_altitude_unit
        