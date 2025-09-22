import pytest
from WindCorrection import WindCorrDialog
import numpy as np
from qgis.PyQt.QtWidgets import QDialog, QTableWidgetItem
from qgis.core import QgsProject
from Units.Velocity import Velocity
from Units.Distance import Distance
from typing import Union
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


def conversion_test(wind_corr_dialog: WindCorrDialog, start_unit: Union[Velocity.Unit, Distance.Unit], end_unit: Union[Velocity.Unit, Distance.Unit], expected_value: float):
    """
    Base for unit conversion tests.
    Args:
        wind_corr_dialog (WindCorrDialog): An instance of WindCorrDialog.
        start_unit (Union[Velocity.Unit, Distance.Unit]): Unit before conversion.
        end unit (Union[Velocity.Unit, Distance.Unit]): Unit after conversion.
        expected_value (float): Expected value after conversion.
    """
    assert type(start_unit) == type(end_unit)
    if isinstance(start_unit, Velocity.Unit):
        column = 2
        combo_box = wind_corr_dialog.speed_unit_combobox
    elif isinstance(start_unit, Distance.Unit):
        column = 0
        combo_box = wind_corr_dialog.altitude_unit_combobox
    else:
        raise ValueError("Value must be of type Velocity or Distance")

    #Change unit to ft/s
    combo_box.setCurrentText(str(start_unit))

    # Set the item in the table's third column (index 2) with a value
    wind_corr_dialog.table.setItem(0, column, QTableWidgetItem("100"))

    # Change the speed unit using the combobox
    combo_box.setCurrentText(str(end_unit))  # Change to ms

    # Fetch the new speed value from the table after conversion
    new_speed_item = wind_corr_dialog.table.item(0, column)
    new_speed_value = float(new_speed_item.text())

    # Assert that the conversion is as expected
    assert np.allclose(new_speed_value, expected_value)  # Allow for small numerical imprecisions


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
    conversion_test(wind_corr_dialog, Velocity.Unit.MS, Velocity.Unit.FS, 328.08399)


def test_100_ms_to_kph(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.MS, Velocity.Unit.KPH, 360.0)


def test_100_ms_to_kn(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.MS, Velocity.Unit.KNOTS, 194.384449)


def test_100_ms_to_mph(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.MS, Velocity.Unit.MPH, 223.693629)


def test_100_fts_to_ms(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.FS, Velocity.Unit.MS, 30.48)


def test_100_fts_to_kph(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.FS, Velocity.Unit.KPH, 109.72800)


def test_100_fts_to_kn(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.FS, Velocity.Unit.KNOTS, 59.2483801)


def test_100_fts_to_mph(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.FS, Velocity.Unit.MPH, 68.1818182)


def test_100_kph_to_ms(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.KPH, Velocity.Unit.MS, 27.7777778)


def test_100_kph_to_fts(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.KPH, Velocity.Unit.FS, 91.1344415)


def test_100_kph_to_kn(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.KPH, Velocity.Unit.KNOTS, 53.9956803)


def test_100_kph_to_mph(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.KPH, Velocity.Unit.MPH, 62.1371192)


def test_100_kn_to_ms(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.KNOTS, Velocity.Unit.MS, 51.4444444)


def test_100_kn_to_fts(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.KNOTS, Velocity.Unit.FS, 168.780986)


def test_100_kn_to_kph(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.KNOTS, Velocity.Unit.KPH, 185.2)


def test_100_kn_to_mph(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.KNOTS, Velocity.Unit.MPH, 115.077945)


def test_100_mph_to_ms(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.MPH, Velocity.Unit.MS, 44.70400)


def test_100_mph_to_fts(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.MPH, Velocity.Unit.FS, 146.666667)


def test_100_mph_to_kph(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.MPH, Velocity.Unit.KPH, 160.9344)


def test_100_mph_to_kn(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Velocity.Unit.MPH, Velocity.Unit.KNOTS, 86.8976242)


def test_100_meters_to_feet(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Distance.Unit.M, Distance.Unit.FT, 328.084)


def test_100_meters_to_miles(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Distance.Unit.M, Distance.Unit.MI, 0.0621371)


def test_100_feet_to_meters(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Distance.Unit.FT, Distance.Unit.M, 30.48)


def test_100_feet_to_miles(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Distance.Unit.FT, Distance.Unit.MI, 0.0189394)


def test_100_miles_to_meters(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Distance.Unit.MI, Distance.Unit.M, 160934.0)


def test_100_miles_to_feet(wind_corr_dialog):
    conversion_test(wind_corr_dialog, Distance.Unit.MI, Distance.Unit.FT, 528000.0)