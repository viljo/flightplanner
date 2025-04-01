import pytest
from qgis.PyQt.QtWidgets import QTabWidget
from FlightPath.Widgets.FlightEventEditor import FlightEventEditor
from FlightPath.FlightEvent import FlightEvent


@pytest.fixture
def flight_event_editor(qapp):
    return FlightEventEditor(None)


@pytest.fixture
def event_by_length() -> FlightEvent:
    return FlightEvent(start_time=0, end_time=10, etype=FlightEvent.Type.BY_LENGTH)


@pytest.fixture
def t0_by_duration() -> FlightEvent:
    e = FlightEvent(start_time=-10, end_time=0)
    e.start_time = 0
    return e


@pytest.fixture
def negative_event_by_duration() -> FlightEvent:
    return FlightEvent(start_time=-10, end_time=0)


@pytest.fixture
def event_by_duration() -> FlightEvent:
    return FlightEvent(start_time=0, end_time=10)


def get_current_index(flight_event_editor: FlightEventEditor) -> int:
    return flight_event_editor.main_widget.currentIndex()


def get_current_widget(flight_event_editor: FlightEventEditor) -> QTabWidget:
    return flight_event_editor.main_widget.currentWidget()


def get_end_time(flight_event_editor: FlightEventEditor) -> str:
    return get_current_widget(flight_event_editor).end_time_input.text()


def get_start_time(flight_event_editor: FlightEventEditor) -> str:
    return get_current_widget(flight_event_editor).start_time_input.text()


def test_flight_event_editor_load_event_none_does_nothing(flight_event_editor: FlightEventEditor):
    assert get_current_index(flight_event_editor) == 0
    flight_event_editor.load_event(None)
    assert get_current_index(flight_event_editor) == 0


def test_flight_event_editor_load_event_with_event_changes_current_index(flight_event_editor: FlightEventEditor, event_by_length):
    flight_event_editor.load_event(event_by_length)

    assert get_current_index(flight_event_editor) == 1


def test_flight_event_editor_load_event_with_default_event_changes_current_index(flight_event_editor: FlightEventEditor, event_by_duration, event_by_length):
    flight_event_editor.load_event(event_by_length)
    flight_event_editor.load_event(event_by_duration)

    assert get_current_index(flight_event_editor) == 0


def test_flight_event_editor_positive_event_prefill_after_sets_start_time_to_end_time(flight_event_editor: FlightEventEditor, event_by_duration: FlightEvent):
    flight_event_editor.prefill_event_time_after(event_by_duration)
    assert int(get_start_time(flight_event_editor)
               ) == event_by_duration.end_time


def test_flight_event_editor_positive_event_prefill_before_sets_start_time(flight_event_editor: FlightEventEditor, event_by_duration: FlightEvent):
    flight_event_editor.prefill_event_time_before(event_by_duration)
    assert int(get_start_time(flight_event_editor)
               ) == event_by_duration.start_time


def test_flight_event_editor_negative_event_prefill_before_sets_end_time(flight_event_editor: FlightEventEditor, negative_event_by_duration: FlightEvent):
    flight_event_editor.prefill_event_time_before(negative_event_by_duration)
    assert int(get_end_time(flight_event_editor)
               ) == negative_event_by_duration.start_time


def test_flight_event_editor_negative_event_prefill_after_sets_end_time(flight_event_editor: FlightEventEditor, negative_event_by_duration: FlightEvent):
    flight_event_editor.prefill_event_time_after(negative_event_by_duration)
    assert int(get_end_time(flight_event_editor)
               ) == negative_event_by_duration.end_time


def test_flight_event_editor_t0_event_prefill_after_sets_start_time(flight_event_editor: FlightEventEditor, t0_by_duration: FlightEvent):
    flight_event_editor.prefill_event_time_after(t0_by_duration)
    assert int(get_start_time(flight_event_editor)
               ) == t0_by_duration.start_time


def test_flight_event_editor_t0_event_prefill_before_sets_end_time(flight_event_editor: FlightEventEditor, t0_by_duration: FlightEvent):
    flight_event_editor.prefill_event_time_before(t0_by_duration)
    assert int(get_end_time(flight_event_editor)
               ) == t0_by_duration.end_time
