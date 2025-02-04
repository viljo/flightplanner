import pytest
from Units.Velocity import Velocity
from FlightPath.Widgets.Components.VelocityInput import VelocityInput

def test_the_correct_type_is_selected(qapp):
    v_input = VelocityInput()
    v_input.velocity_input.setText("100")
    v_input.selection.setCurrentIndex(Velocity.Type.__index__(Velocity.Type.KMH))

    v = v_input.velocity()
    assert v.velocity == 100
    assert v.vtype == Velocity.Type.KMH

def test_set_input_selects_correct_type(qapp):
    v_input = VelocityInput()

    v_input.set_input(Velocity(100,Velocity.Type.KNOTS))

    v = v_input.velocity()
    assert v.velocity == 100
    assert v.vtype == Velocity.Type.KNOTS

def test_clear_resets_widget_state(qapp):

    v_input = VelocityInput()

    v_input.set_input(Velocity(100,Velocity.Type.KNOTS))

    v_input.clear()

    assert int(v_input.velocity_input.text()) == 0
    assert v_input.selection.currentIndex() == 0

def test_velocity_is_zero_after_clear(qapp):

    v_input = VelocityInput()

    v_input.set_input(Velocity(100,Velocity.Type.KNOTS))

    v_input.clear()

    v = v_input.velocity()
    assert v.is_zero()

def test_is_zero_after_clear(qapp):
    v_input = VelocityInput()

    v_input.set_input(Velocity(100,Velocity.Type.KNOTS))

    v_input.clear()
    assert v_input.is_zero()
