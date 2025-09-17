import pytest
from WindCorrection import WindCorrDialog
import numpy as np
from qgis.PyQt.QtWidgets import QDialog, QTableWidgetItem
from qgis.core import QgsProject
import json
from unittest.mock import MagicMock, patch


@pytest.fixture
def wind_corr_dialog(qapp):
    return WindCorrDialog(QDialog)


@pytest.fixture(autouse=True)
def mock_qgsproject_instance():
    storage = {}

    def writeEntry(group, key, value):
        storage[(group, key)] = value
        return True

    def readEntry(group, key, default=None):
        value = storage.get((group, key), default)
        success = (group, key) in storage
        return value, success

    mock_project = MagicMock()
    mock_project.writeEntry.side_effect = writeEntry
    mock_project.readEntry.side_effect = readEntry

    with patch("qgis.core.QgsProject.instance", MagicMock(return_value=mock_project)):
        yield


def test_add_row_method(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    wind_corr_dialog_instance.add_row()
    
    rows = wind_corr_dialog_instance.table.rowCount()

    assert rows == 2


def test_delete_row_method(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    wind_corr_dialog_instance.table.selectRow(0)

    wind_corr_dialog_instance.delete_row()

    rows = wind_corr_dialog_instance.table.rowCount()

    assert rows == 0


def test_save_data(wind_corr_dialog):
    project = QgsProject.instance()

    wind_corr_dialog_instance = wind_corr_dialog

    wind_corr_dialog_instance.table.setItem(0, 0, QTableWidgetItem("100"))
    wind_corr_dialog_instance.table.setItem(0, 1, QTableWidgetItem("100"))
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    wind_corr_dialog_instance.save_data()

    data_json_str, success = project.readEntry("WindCorrection", "wind_data", "")

    assert success

    data = json.loads(data_json_str)
    data_arr = np.array([list(sub_dict.values()) for sub_dict in data.values()])

    assert float(data_arr[0,0]) == 100.0
    assert float(data_arr[0,1]) == 100.0
    assert float(data_arr[0,2]) == 100.0


def test_100_ms_to_fts(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(1)  # Index 1 corresponds to ft/s

    # Fetch the new speed value from the table after conversion
    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    # Assert that the conversion is as expected
    assert np.allclose(new_speed_value, 328.08399)  # Allow for small numerical imprecisions


def test_100_ms_to_kph(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(2)  # Change to km/h

    # Fetch the new speed value from the table after conversion
    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    # Assert that the conversion is as expected
    assert np.allclose(new_speed_value, 360)  # Allow for small numerical imprecisions


def test_100_ms_to_kn(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(3)  # Change to knot

    # Fetch the new speed value from the table after conversion
    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    # Assert that the conversion is as expected
    assert np.allclose(new_speed_value, 194.384449)  # Allow for small numerical imprecisions


def test_100_ms_to_mph(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(4)  # Change to mph

    # Fetch the new speed value from the table after conversion
    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    # Assert that the conversion is as expected
    assert np.allclose(new_speed_value, 223.693629)  # Allow for small numerical imprecisions


def test_100_fts_to_ms(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    #Change unit to ft/s
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(1)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(0)  # Change to ms

    # Fetch the new speed value from the table after conversion
    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    # Assert that the conversion is as expected
    assert np.allclose(new_speed_value, 30.48)  # Allow for small numerical imprecisions


def test_100_fts_to_kph(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    #Change unit to ft/s
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(1)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(2)  # Change to kph

    # Fetch the new speed value from the table after conversion
    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    # Assert that the conversion is as expected
    assert np.allclose(new_speed_value, 109.72800)  # Allow for small numerical imprecisions


def test_100_fts_to_kn(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    #Change unit to ft/s
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(1)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(3)  # Change to knot

    # Fetch the new speed value from the table after conversion
    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    # Assert that the conversion is as expected
    assert np.allclose(new_speed_value, 59.2483801)  # Allow for small numerical imprecisions


def test_100_fts_to_mph(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    #Change unit to ft/s
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(1)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(4)  # Change to mph

    # Fetch the new speed value from the table after conversion
    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    # Assert that the conversion is as expected
    assert np.allclose(new_speed_value, 68.1818182)  # Allow for small numerical imprecisions


def test_100_kph_to_ms(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to km/h
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(2)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(0)  # Change to m/s

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 27.7777778)  # 100 km/h -> m/s


def test_100_kph_to_fts(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to km/h
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(2)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(1)  # Change to ft/s

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 91.134444)  # 100 km/h -> ft/s


def test_100_kph_to_kn(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to km/h
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(2)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(3)  # Change to knots

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 53.9956803)  # 100 km/h -> kn


def test_100_kph_to_mph(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to km/h
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(2)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(4)  # Change to mph

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 62.1371192)  # 100 km/h -> mph


def test_100_kn_to_ms(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to knots
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(3)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(0)  # Change to m/s

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 51.444444)  # 100 knots -> m/s


def test_100_kn_to_fts(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to knots
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(3)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(1)  # Change to ft/s

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 168.780986)  # 100 knots -> ft/s


def test_100_kn_to_kph(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to knots
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(3)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(2)  # Change to km/h

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 185.2)  # 100 knots -> km/h


def test_100_kn_to_mph(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to knots
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(3)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(4)  # Change to mph

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 115.077945)  # 100 knots -> mph


def test_100_mph_to_ms(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to mph
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(4)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(0)  # Change to m/s

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 44.704)  # 100 mph -> m/s


def test_100_mph_to_fts(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to mph
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(4)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(1)  # Change to ft/s

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 146.6667)  # 100 mph -> ft/s


def test_100_mph_to_kph(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to mph
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(4)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(2)  # Change to km/h

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 160.9344)  # 100 mph -> km/h


def test_100_mph_to_kn(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Change unit to mph
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(4)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(3)  # Change to kn

    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    assert np.allclose(new_speed_value, 86.897624)  # 100 mph -> kn


def test_100_meters_to_feet(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Start with "meters"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(0)

    # Input 100 meters in the altitude column
    wind_corr_dialog_instance.table.setItem(0, 0, QTableWidgetItem("100"))

    # Change to "feet"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(1)  # feet

    # Verify the converted value
    converted_item = wind_corr_dialog_instance.table.item(0, 0)
    converted_value = float(converted_item.text())
    assert np.allclose(converted_value, 328.084, rtol=1e-5)  # 100 meters -> feet


def test_100_meters_to_miles(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Start with "meters"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(0)

    # Input 100 meters in the altitude column
    wind_corr_dialog_instance.table.setItem(0, 0, QTableWidgetItem("100"))

    # Change to "miles"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(2)  # miles

    # Verify the converted value
    converted_item = wind_corr_dialog_instance.table.item(0, 0)
    converted_value = float(converted_item.text())
    assert np.allclose(converted_value, 0.0621371, rtol=1e-5)  # 100 meters -> miles


def test_100_feet_to_meters(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Start with "feet"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(1)

    # Input 100 feet in the altitude column
    wind_corr_dialog_instance.table.setItem(0, 0, QTableWidgetItem("100"))

    # Change to "meters"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(0)  # meters

    # Verify the converted value
    converted_item = wind_corr_dialog_instance.table.item(0, 0)
    converted_value = float(converted_item.text())
    assert np.allclose(converted_value, 30.48, rtol=1e-5)  # 100 feet -> meters


def test_100_feet_to_miles(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Start with "feet"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(1)

    # Input 100 feet in the altitude column
    wind_corr_dialog_instance.table.setItem(0, 0, QTableWidgetItem("100"))

    # Change to "miles"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(2)  # miles

    # Verify the converted value
    converted_item = wind_corr_dialog_instance.table.item(0, 0)
    converted_value = float(converted_item.text())
    assert np.allclose(converted_value, 0.0189394, rtol=1e-5)  # 100 feet -> miles


def test_100_miles_to_meters(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Start with "miles"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(2)

    # Input 100 miles in the altitude column
    wind_corr_dialog_instance.table.setItem(0, 0, QTableWidgetItem("100"))

    # Change to "meters"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(0)  # meters

    # Verify the converted value
    converted_item = wind_corr_dialog_instance.table.item(0, 0)
    converted_value = float(converted_item.text())
    assert np.allclose(converted_value, 160934.0, rtol=1e-5)  # 100 miles -> meters


def test_100_miles_to_feet(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    # Start with "miles"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(2)

    # Input 100 miles in the altitude column
    wind_corr_dialog_instance.table.setItem(0, 0, QTableWidgetItem("100"))

    # Change to "feet"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(1)  # feet

    # Verify the converted value
    converted_item = wind_corr_dialog_instance.table.item(0, 0)
    converted_value = float(converted_item.text())
    assert np.allclose(converted_value, 528000.0, rtol=1e-5)  # 100 miles -> feet