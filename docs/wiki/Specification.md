# Mission Planning Specification

## Mission Goal
- Provide an English-language QGIS plugin to design multi-asset, time-synchronised missions for airborne and ground units.
- Ensure manoeuvres can be communicated using tactical terminology (e.g., "30° bank turn", "increase speed to …", "dive at X g / X °").
- Support all common manoeuvre commands issued to a pilot.
- Support all common methods a mission planner uses to draw or adjust a flight path.

## Project Artifacts
- **QGIS FlightPlanner** – primary planning plugin implementing all mission design, dependency, and wind-correction workflows described herein.
- **QGIS Baps Legacy Import** – companion importer that converts legacy Baps Design projects into QGIS layers with preserved metadata.
- **QGIS OpenInventor Export** – companion exporter that produces OpenInventor `.iv` vector geometry and GeoJSON mission packages.

## Localisation and Formatting
- UI text and code comments are English only.
- Numeric and date formatting follows Swedish conventions (comma decimal separator, spaced thousands, Swedish/ISO date order) across UI, reports, exports, and validation messages.

## Target Platforms and Dependencies
- QGIS 3.x on Windows, Debian 12+ Linux, and macOS (Intel & Apple Silicon).
- Python stack: PyQt, QGIS core/gui APIs, GDAL/OGR, NumPy; optional pyproj and geoid grids to maintain SWEREF workflows.

## Deployment Channels
1. Public QGIS Plugin Repository.
2. Offline/local QGIS plugin feeds.
3. CI-produced `.zip` artifacts for manual installation.

## Flight Mechanics Features
### Velocity Units and Conversions
- Speed units: Mach (ISA model), km/h, m/s, knots, flight level.
- Height references for velocity profiles: optional vertical speed inputs tied to altitude changes.
- Relative descriptors: Ground Speed (GS), True Airspeed (TAS), and Calibrated Airspeed (CAS).

### Angles and Headings
- Support both true north and magnetic north, with conversions and terminology for side/aspect angles and target aspect (relative to another object or track).
- Angle units may be expressed in degrees or radians.

### Coordinate Systems and Formats
- Systems: SWEREF99, WGS84, MGRS, RT90 (legacy/optional), geocentric ECEF X/Y/Z.
- Formats: DMS (degrees–minutes–seconds), DD (decimal degrees), DDM (degrees–decimal minutes), ECEF XYZ.

### Manoeuvre Examples
- “Turn left 30° bank to roll out heading 045°.”
- “Accelerate to Mach 0.92 while maintaining level flight.”
- “Climb at 15 m/s to reach 5 000 m, then hold 420 KT on the new level.”
- “Descend at −6° to 300 m and hold 3 g throughout the dive.”

Mission commanders remain responsible for when these commands are issued; timing is tracked in the plan, but the pilot directive itself does not embed the schedule.

### Altitude References
- MSL (Mean Sea Level).
- Geoid height (e.g., SWEN17_RH2000 model for SWEREF/WGS).
- Ellipsoidal height.
- RFN height system.
- Height above ground (future enhancement).

## Flight Paths and Mission Structures
- A mission (project) may include several flight paths; each flight path is constructed from segments linked in sequence to form a continuous chain.
- Paths originate at T₀, a fixed point in space (FOX point), and typically extend both backward (pre‑T₀, negative time) and forward (post‑T₀, positive time).
- A flight path’s T₀ position can be defined relative to another flight path’s T₀ point, an arbitrary point along the path, or any of its segment anchors. Supported relation types are: free flight (position/height relation), direct attack (side/aspect angle and distance/height relations), and dogleg.
- Flight paths may loop so their start and end connect (racetrack patterns).

## Segments
- Segments are defined flight manoeuvres such as straight legs, banked turns, climb/dive legs, and speed changes; add-ons (corridors, delay curves, fans, annotations) enrich directives.
- The chaining of segments ensures each segment’s start state (position, altitude, heading, speed) is the previous segment’s end state.

## Global Segments
- Global segments are “disconnected” segments that can be applied on arbitrary portions of the path using explicit start anchors.
- Start anchors may reference an absolute time in the overall track or a time offset from any segment’s start or end point.
- Endpoints can flow from segment parameters (e.g., duration = 10 s) or from achieving a target parameter (e.g., speed reaches 100 m/s or altitude reaches 300 m).
- They operate similarly to normal segments (e.g., “10 s after Segment 2 end, decelerate at 2 g until 200 KT”).
- Multiple global segments can exist in parallel.

## Support Graphics and Annotations
- Time markers (automatic/manual) with configurable intervals and text rotation, per track.
- Delay curves limited to single 180° or 90° + straight + 90° geometries to maintain consistent bank commands.
- Corridors (expand/combiner), fans, comment texts (time-anchored or free-floating, rotatable).
- T₀ boxes aligned to track heading, centred on the T₀ point, with configurable length and width.

## Spatial Editing Tools
- Rotate individual or grouped tracks around the T₀ point.
- Translate tracks in X/Y (adjusting the T₀ position) individually or in groups.
- Draw symbols (circles, arcs, rectangles, squares, points) and import vector graphics/coordinate lists depicting operation areas.

## Wind Correction Principles
- T₀ point remains fixed; commanded courses, bank angles, and airspeeds match pilot guidance despite wind.
- Straight segments retain planned courses (pilots compensate for drift).
- Banked turns keep commanded bank angles but lose perfect ground-circle symmetry under crosswinds.
- Wind-correction logic must be exportable as a standalone module for other software.

## Planning Workflow
1. Activate the flight-path tool.
2. Create or select a track layer.
3. Enter T₀ parameters (speed, altitude, course, position) or specify offsets relative to a parent track (e.g., 5 km south, –2 km altitude).
4. Place or adjust segments via mouse (CAD-style) or UI panels; the track redraws instantly, reflecting manoeuvre commands and dependencies.
5. Save the QGIS project for future refinement or export artefacts for downstream execution.

## Import, Export, Geodesy, and Metadata
- **Baps-design import (QGIS Baps Legacy Import plugin):** parse `.iv` geometry plus `.info`/`.hist` metadata, transform SWEREF93 coordinates/RFN heights into SWEREF99, build layers, and retain metadata (RFN height kept for reference though height is encoded in geocentric coordinates).
- **Baps-design legacy export:** convert active-layer CRS data to SWEREF93 geocentric `.iv` (geometry + vector support graphics; no external metadata). Intended for standard OpenInventor consumers rather than the original Baps design application.
- **Standard GeoJSON export:** retain the current layer CRS with mission/path metadata embedded in feature properties for standalone consumption (navigation systems, mission planning tools, etc.).

## Architecture Overview
- `FlightPlanner`, `CurveDrawingTool`, `FlightPath`, `FlightEvent`, `FlightPathHandler`, `FlightRelationManager`, `Track`, `TrackSymbolizer`, and `OpenInventor` manage UI, segment logic, dependencies, and data conversion.
- Support libraries (`Units`, `LocalSweref`, Catmull-Rom spline helper, validation utilities) provide reusable components.

## Testing and Automation
- Pytest suites for flight mechanics, UI, and OpenInventor round-trips.
- Regression harness comparing outputs with legacy artefacts.
- GitLab CI parent pipeline triggers manual Docker build/push and MR pytest with coverage guard; scripts cover localisation rules, local testing, and automated “latest” zip packaging.

## Documentation and Assets
- `README`, `README-ARCHITECTURE`, `metadata.txt`, and `TODO_FEATURES.md` accompanied by bundled legacy examples for regression testing.

## Outstanding Work
- Baps design parity validation suite (test vectors, tolerances, automation).
- Detailed segment/add-on specifications (inputs, equations, UI behaviour).
- Testing matrix (supported QGIS/OS versions, manual and automated QA).
