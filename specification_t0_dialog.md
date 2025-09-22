# T0 Dialog Specification

## Purpose

Provide a live, form-based workflow for defining the initial (T0) state of a flight path—including its layer metadata and target drawing layer—without requiring an explicit layername popup or "Create" button. All inputs update the path immediately. The dialog can be compressed/compacted when user wanrt more realestate.

## Inputs

The dialog (dock) exposes the following editable sections from top to bottom:

1. **Layer Targeting & Metadata**
   - **Drawing / Projection Layer** selector: lists every layer in the project (vector, raster, or tile-based); choosing a layer determines the CRS and destination dataset used for rendering. The CRS is displayed alongside the layer name. Changing the target layer updates the map canvas to that layer’s CRS and reinitializes the T0 parameters. The first tile layer is selected by default. If no tilelayer is present create one with OSM SWEREF99 TM crs and select it as target. 

   - **Track Type** selector.

2. **Layer Name**
   - Editable text field prefilled withhe provisional name (e.g., `Layer 1`).

3. **T0 Parameters**
   - **Velocity**: numeric field + unit selector (arrow ↑/↓ adjust by 1 unit, Shift+arrow multiplies the step by 10). Mach numbers are handled with stepping1/100 and 1/10. Mach numbers are shifted 1/100 and 1/10.
   - **Course**: degrees from north (0–360) with the same arrow behaviour. Selectable types:
     - Degrees
	 - Radians
   - **Altitude / Height**: arrow handling mirrors the position fields. Height system selectable types:
     - Geoid: SWEN17_RH2000
	 - Sweref99 Ellipsoid
	 - wgs84 Elipsoid
	 - RH70 
	 - RH2000
	 - RFN height system
   - **Position**: selectable formats
     - SWEREF99 Latitude/Longitude (DD, DMS, DDM)
     - WRT84 Latitude/Longitude (DD, DMS, DDM)
     - MGRS
     - RT90
     - Geocentric X/Y/Z

   Position format notes:
   - Default positions is fetched from central default settings cache. For now we hardcode Stockholm (59.3293° N, 18.0686° E, height 0 m) in the selected Drawing / Projection Layer target. When the dialog and layer is created the target layer should center and zoom to this location. Zoom should be so that approx 100x100km is visible.
   - Latitude/Longitude formats:
     - **DD** – single decimal-degree fields for latitude/longitude plus height.
     - **DMS** – three inputs per axis (degrees, minutes, seconds) with automatic handling of negative values via the degree sign.
     - **DDM** – degree field plus decimal minutes field per axis.
     - Switching formats preserves the current coordinate; the dialog normalises and redisplays the value in the selected precision.
   - **Keyboard adjustments**
     - Arrow ↑ increases the focused numeric field by 1 unit; arrow ↓ decreases it by 1.
     - Holding **Shift** scales the step by ×10 (e.g., ±10 units for arrows, ±10 minutes/seconds where applicable).
     - Arrow adjustments commit immediately; the value is applied even if the field retains focus.

## Live Updates

- Manual edits commit when the field loses focus or the user presses Enter.
- Arrow-key adjustments commit instantly (they count as explicit value changes even while the control retains focus).
- If the layer-name field commits a change, rename the underlying memory layer immediately and emit any necessary project notifications.
- Validation errors (e.g., invalid lat/long string) surface as warnings but do not crash the UI.

## Default Geometry

- When no events have been added, the path mirrors the legacy behaviour: render the T0 marker and any existing zero-length track without synthesising an artificial segment.
- Time-marker generation uses the same code path as full track rendering; the T0 path is not treated specially beyond the absence of events.

## Error Handling & Safeguards

- Unsupported formats revert to clearing the relevant inputs rather than raising exceptions.
- Programmatic changes (e.g., loading a saved path) temporarily suspend auto-updates to avoid recursion.


