import pytest
from FlightPath.Widgets.Components.ComboInputs.AccelerationInput import AccelerationInput, Acceleration


@pytest.fixture
def default_acceleration_input(qapp) -> AccelerationInput:
    return AccelerationInput()


def test_acceleration_set_acceleration_sets_acceleration(default_acceleration_input: AccelerationInput):

    expected_acc = Acceleration(10)
    default_acceleration_input.set_acceleration(expected_acc)

    assert default_acceleration_input.acceleration() == expected_acc
