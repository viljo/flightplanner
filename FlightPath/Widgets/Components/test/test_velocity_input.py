import math
import pytest
from Units.Velocity import Velocity
from FlightPath.Widgets.Components.VelocityInput import VelocityInput


@pytest.fixture
def default_velocity_input(qapp):
    return VelocityInput()


def test_the_correct_type_is_selected(default_velocity_input: VelocityInput):
    default_velocity_input.set_input(Velocity(100, Velocity.Unit.KPH))

    v: Velocity = default_velocity_input.velocity()
    assert v.value == 100
    assert v.unit == Velocity.Unit.KPH


def test_set_input_selects_correct_type(default_velocity_input: VelocityInput):
    default_velocity_input.set_input(Velocity(100, Velocity.Unit.KNOTS))

    v: Velocity = default_velocity_input.velocity()
    assert v.value == 100
    assert v.unit == Velocity.Unit.KNOTS


def test_clear_resets_widget_state(default_velocity_input: VelocityInput):

    default_velocity_input.set_input(Velocity(100, Velocity.Unit.KNOTS))
    default_velocity_input.clear()

    assert math.isclose(float(default_velocity_input.velocity_input.text()), 0)
    assert default_velocity_input.selection.currentIndex() == 0


def test_velocity_is_zero_after_clear(default_velocity_input):
    default_velocity_input.set_input(Velocity(100, Velocity.Unit.KNOTS))
    default_velocity_input.clear()

    assert default_velocity_input.velocity().is_zero()


def test_is_zero_after_clear(default_velocity_input):
    default_velocity_input.set_input(Velocity(100, Velocity.Unit.KNOTS))
    default_velocity_input.clear()

    assert default_velocity_input.is_zero()


def test_velocity_is_zero_when_input_is_empty(default_velocity_input):
    default_velocity_input.set_input(Velocity(0, Velocity.Unit.KNOTS))
    default_velocity_input.velocity_input.clear()
    assert default_velocity_input.velocity() == Velocity(0)


def test_velocity_is_zero_when_input_is_disabled(default_velocity_input):
    default_velocity_input.set_input(Velocity(0, Velocity.Unit.KNOTS))
    default_velocity_input.setEnabled(False)
    assert default_velocity_input.velocity() == Velocity(0)


def test_velocity_is_not_zero_when_input_is_minus(default_velocity_input):
    default_velocity_input.velocity_input.setText("-")
    assert not default_velocity_input.is_zero()


def test_velocity_is_not_changed_after_unit_changed(default_velocity_input: VelocityInput):
    default_velocity_input.set_input(Velocity(100, Velocity.Unit.KNOTS))
    default_velocity_input.selection.setCurrentIndex(Velocity.Unit.KPH)
    assert math.isclose(
        default_velocity_input.velocity().as_knots(), 100, abs_tol=0.01)
