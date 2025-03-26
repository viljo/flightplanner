import pytest
from qgis.PyQt.QtTest import QSignalSpy
from FlightPath.Widgets.Components.FlightEventAddonInput import FlightEventAddonInput
from FlightPath.FlightEvent import FlightEvent


@pytest.fixture
def default_input(qapp):
    return FlightEventAddonInput()


def select_button(default_input: FlightEventAddonInput, id: FlightEvent.AddOn.Option):
    default_input.button_group.button(id).setChecked(True)


def test_default_input_returns_default_output(default_input):
    option, width, count = default_input.addon()
    assert option == FlightEvent.AddOn.Option.NONE
    assert width == 100
    assert count == 1


def test_corridor_input_returns_corridor_output(default_input):
    default_input.set_addon(FlightEvent.AddOn(
        FlightEvent.AddOn.Option.CORRIDOR, 100, 2))
    option, width, count = default_input.addon()
    assert option == FlightEvent.AddOn.Option.CORRIDOR
    assert width == 100
    assert count == 2


def test_ValueError_is_raised_when_width_is_empty_and_option_is_not_none(default_input):
    default_input.corridor.setChecked(True)
    default_input.addon_option_width.clear()
    with pytest.raises(ValueError):
        _ = default_input.addon()


def test_selection_changed_is_emitted_when_radio_button_is_selected(default_input):
    selection_changed_spy = QSignalSpy(default_input.selectionChanged)
    default_input.set_addon(FlightEvent.AddOn(
        FlightEvent.AddOn.Option.CORRIDOR))
    assert len(selection_changed_spy) == 1
    assert selection_changed_spy[0][0] == FlightEvent.AddOn.Option.CORRIDOR


def test_disable_option_disables_option(default_input):
    default_input.set_addon_option_enabled(
        FlightEvent.AddOn.Option.CORRIDOR, False)
    assert not default_input.corridor.isEnabled()


def test_call_addon_after_clear_returns_default_values(default_input):
    default_input.set_addon(FlightEvent.AddOn(
        FlightEvent.AddOn.Option.CORRIDOR, 100, 2))
    default_input.clear()
    option, width, count = default_input.addon()
    assert option == FlightEvent.AddOn.Option.NONE
    assert width == 100
    assert count == 1
