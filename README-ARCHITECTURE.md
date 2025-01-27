## Idea
* Make a general stucture for collection of units from user input, conversion to SI-units, and calling nessesary functions
* Collects responsibility for conversion instead of hanving sprinkled asserts and if statements in many functions
* Have flight simulation functions (FlightEvent, FlightPath, ..) S.I - units.

## SI-units to handle
*Position [x,y] or [x,y,z] in by CRF with unit meter [m]

## Other units
|                | [SI-unit]   | Comparable units |
|                | ----------- | ----------- |
|Spatial position| [m]         | (x,y,z) in CRS in [m], other CRS [degrees(lat/long/alt),...]       |
|Velocity        | [m/s]       | [km/h], [MAC], [knot], [mi/h]       |
|Acceleration    | [m/s^2]     | []
|Banking angle   | [rad]       | [degrees]
|Temperature     | [K]         | [degrees C], [F]     |
|Pressure        | [Pa]        | [bar]   |



## Questions
*Where in the current structure should the conversion happen
*Does the program need a memory of which unit is the original input (for testing t.ex)?


## Current structure for unit handeling
### FlightEvent
    * Start time
    * End time
    * Initial position
    * Velocity
    * Banking angle

### FlightPath: Contains the valibles for the initial conditions in the point t = 0
    * Initial Velocity
    * Initial position
    * Initial rotation (0 is north)