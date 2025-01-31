# FlightEventInputs

The overall software architecture for `FlightEventInputs` is that subclasses should emit signals, which `FlightEventEditor` picks up.

## Provides

An interface to be used by subclasses to create flight events.

## Usage

### In `FlightEvent`
- Add `BY_MY_TYPE` to the `FlightEvent.Type` enum.
  
### In `FlightEventInputs`

Create the following skeleton:
```python
class FlightByMyType('FlightEventInput'):

    def __init__(self):
        super().__init__()

        # Define the widget's UI
        ...
        # connect button clicks to slots,
        # such as Create button to `save_event`,
        # and connect dependencies between radio button groups, etc

    def load_event(self, event: 'FlightEvent' | None = None):
        # Load the event into the ui elements
        # Events with etype not FlightEvent.Type.BY_MY_TYPE
        # or if event is None should always clear the UI.
        ...

    def refresh(self):
        # Refresh the widget
        ...

    def save_event(self):
        # 
        # Save the event, reading input from ui elements
        ...
        # It is imparative to use the specific
        # FlightEvent.Type.BY_MY_TYPE
        # emit super().event_saved signal
        # catch (ValueError, AssertionErrors) as e and emit
        # super().event_input_failed.emit(str(e))
```

> *I can't stess enough how imparative using __`the specific FlightEvent.Type.BY_MY_TYPE`__ is.*

### In `FlightEventEditor`

- Instantiate a `MyFlightEventCreator` and add it to the tab widget.
- Connect the signals `event_saved`, `event_modified` and `event_input_failed` to `FlightEventEditor`.

`FlightEventEditor` will then handle the signals and forwards them to the `CurveDrawingTool`.

