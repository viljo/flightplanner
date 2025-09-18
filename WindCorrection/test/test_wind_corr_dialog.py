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


def speed_unit_conversion_test(start_index: int, end_index: int, expected_value: float, wind_corr_dialog_instance: WindCorrDialog):
    wind_corr_dialog_instance.clear()

    #Change unit to ft/s
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(start_index)

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog_instance.table.setItem(0, 2, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    wind_corr_dialog_instance.speed_unit_combobox.setCurrentIndex(end_index)  # Change to ms

    # Fetch the new speed value from the table after conversion
    new_speed_item = wind_corr_dialog_instance.table.item(0, 2)
    new_speed_value = float(new_speed_item.text())

    # Assert that the conversion is as expected
    assert np.allclose(new_speed_value, expected_value)  # Allow for small numerical imprecisions


def distance_unit_conversion_test(start_index: int, end_index: int, expected_value: float, wind_corr_dialog_instance: WindCorrDialog):
    # Start with "meters"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(start_index)

    # Input 100 meters in the altitude column
    wind_corr_dialog_instance.table.setItem(0, 0, QTableWidgetItem("100"))

    # Change to "feet"
    wind_corr_dialog_instance.altitude_unit_combobox.setCurrentIndex(end_index)  # feet

    # Verify the converted value
    converted_item = wind_corr_dialog_instance.table.item(0, 0)
    converted_value = float(converted_item.text())
    assert np.allclose(converted_value, expected_value, rtol=1e-5)  # 100 meters -> feet


def test_add_row_method(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    wind_corr_dialog_instance.clear()

    wind_corr_dialog_instance.add_row()
    
    rows = wind_corr_dialog_instance.table.rowCount()

    assert rows == 2


def test_delete_row_method(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    wind_corr_dialog_instance.clear()

    wind_corr_dialog_instance.table.selectRow(0)

    wind_corr_dialog_instance.delete_row()

    rows = wind_corr_dialog_instance.table.rowCount()

    assert rows == 0


def test_save_data(wind_corr_dialog):
    project = QgsProject.instance()

    wind_corr_dialog_instance = wind_corr_dialog

    wind_corr_dialog_instance.clear()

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
    speed_unit_conversion_test(0, 1, 328.08399, wind_corr_dialog_instance)


def test_100_ms_to_kph(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(0, 2, 360.0, wind_corr_dialog_instance)


def test_100_ms_to_kn(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(0, 3, 194.384449, wind_corr_dialog_instance)


def test_100_ms_to_mph(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(0, 4, 223.693629, wind_corr_dialog_instance)


def test_100_fts_to_ms(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(1, 0, 30.48, wind_corr_dialog_instance)


def test_100_fts_to_kph(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(1, 2, 109.72800, wind_corr_dialog_instance)

def test_100_fts_to_kn(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(1, 3, 59.2483801, wind_corr_dialog_instance)


def test_100_fts_to_mph(wind_corr_dialog):
    # Access the fixture, which provides a working dialog instance
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(1, 4, 68.1818182, wind_corr_dialog_instance)


def test_100_kph_to_ms(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(2, 0, 27.7777778, wind_corr_dialog_instance)


def test_100_kph_to_fts(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(2, 1, 91.1344415, wind_corr_dialog_instance)


def test_100_kph_to_kn(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(2, 3, 53.9956803, wind_corr_dialog_instance)


def test_100_kph_to_mph(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(2, 4, 62.1371192, wind_corr_dialog_instance)


def test_100_kn_to_ms(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(3, 0, 51.4444444, wind_corr_dialog_instance)


def test_100_kn_to_fts(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(3, 1, 168.780986, wind_corr_dialog_instance)


def test_100_kn_to_kph(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(3, 2, 185.2, wind_corr_dialog_instance)


def test_100_kn_to_mph(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(3, 4, 115.077945, wind_corr_dialog_instance)


def test_100_mph_to_ms(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(4, 0, 44.70400, wind_corr_dialog_instance)


def test_100_mph_to_fts(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(4, 1, 146.666667, wind_corr_dialog_instance)


def test_100_mph_to_kph(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(4, 2, 160.9344, wind_corr_dialog_instance)


def test_100_mph_to_kn(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog

    speed_unit_conversion_test(4, 3, 86.8976242, wind_corr_dialog_instance)


def test_100_meters_to_feet(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog
    distance_unit_conversion_test(0, 1, 328.084, wind_corr_dialog_instance)


def test_100_meters_to_miles(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog
    distance_unit_conversion_test(0, 2, 0.0621371, wind_corr_dialog_instance)


def test_100_feet_to_meters(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog
    distance_unit_conversion_test(1, 0, 30.48, wind_corr_dialog_instance)


def test_100_feet_to_miles(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog
    distance_unit_conversion_test(1, 2, 0.0189394, wind_corr_dialog_instance)


def test_100_miles_to_meters(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog
    distance_unit_conversion_test(2, 0, 160934.0, wind_corr_dialog_instance)


def test_100_miles_to_feet(wind_corr_dialog):
    wind_corr_dialog_instance = wind_corr_dialog
    distance_unit_conversion_test(2, 1, 528000.0, wind_corr_dialog_instance)