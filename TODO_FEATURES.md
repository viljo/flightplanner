
| **Function**           | **Description**                                                                                   | **Status** |
|------------------------|---------------------------------------------------------------------------------------------------|------------|
| **FlightEvent** | | |
| Straight flight | | Done |
| Banked angle flight | Type: By tstart, tend, banking angle. Unknown: course change | Done |
| Banked angle flight | Type: By banking angle, course changed. Input: banking angle, course change, tend. Unknown: tstart | |
| Accend flight | | |
| Decent flight | | |
| Velocity changes/Accelerations | Input: Different velocities m/s, MAC | TBD || **FlightPath** |||
| Time managing for negative to positive time | | |
| Clicking on a highlight FlightEvents on canvas | Ties together with Modify FlightEvent after initial creation | Ongoing |
| Modify FlightEvent after initial creation | | Done |
| Labels for timestamps  | | Ongoing |
| Add FLight Event | | Done |
| Remove FlightEvent     | | Pipeline |
| Addon: Labels for timestamps | | Ongoing |
| Addon: Corridor | | Ongoing |
| Addon: Sun feather | | |
| Addon: Delay turn | | |
| Addon: Inverted sun feather (convergent path?) | | |
| **Track** | | |
| Adding Track | | |
| Removing a track | It can be done by 
removing the layer on which it sits. "Memory leaks" might need to be adressed. | Ongoing |
| Adding multiple tracks | One track per layer | |
| Relative tracks | When a track should be related to another. I.e. starting position is perpendicular to another track direction at a certain point. | |
| **General** | | |
| Time managing for negative to positive time | Will be inpactfull for Track/Path/Event since the point t = 0 will be the source of all rendering.  | |
| Using CRS in [m] | SWEREF99 | |
| CRS not in [m] | Other CRS, degree based | |
| Changing CRS | In QGIS, CRS can be changed. Need to make sure that                                                | |
| CRS-conversion convergence | See if there is a way to enable calculation errors when changing |            |
| Wind correction | | | 
| **Output** | | |
| G-force calculation | | |
| Export | | |
| Geometry/drawing layers | Needs implementation in the small application, but is already available in QGIS otherwise | |
| Changing linetype, colour etc. for Track Layers | Needs implementation in the small application, but is already available in QGIS otherwise | | | Available LayerSetting in widget? | | | 
| Add MenuBar | To avoid having excessive buttons in the application. Can be used for save, undo, redo etc. | |
