# Mission Planning Roadmap

## Design philosophy
- **Phase 1 – Parity:** Replace the MATLAB "Baps design" pipeline with feature parity and near-identical calculations. Legacy imports serve integration testing; historic scenarios may later be redrawn natively.
- **Phase 2 – Improvement:** Deliver physics and workflow enhancements after parity is qualified.

## Minimum Viable Product
- Segment types: straight leg, banking turn, altitude change, height change.
- Flight mechanics: Groundspeed, Airspeed, Ground distance vs flight path distance, Mach calculation.
- Unit conversions speed: m/s, Mach, km/h, knots.
- Unit conversions heading: magnetic north, true north.
- Unit conversions heights: meters, feet, flight level.
- Coordinate support: SWEREF99 + WGS84 formats (DMS, DD, DDM).
- Wind correction: Wind on fixed altitudes (no interpolation).
- Support graphics: delay curve, corridor, T₀ boxes, fan out/fan in, automatic time markers.
- Flight path relations: free flight; direct attack.
- Baps Design calculations parity and regression test harness.
- Legacy openinventor .iv export.
- Project/mission default settings and settings menu.
- Flightpath settings menu (could maybe be handled in the qgis layer properties).
- Program info/help menu.

## Version 1
- Editing tools: rotation and translation of single or grouped tracks.
- Segment extensions: altitude-change and speed-change segments.
- Support graphics: manual time-marker intervals with rotation, comment texts.
- Dependencies: relate to arbitrary time points on other tracks; dogleg relation type.
- Coordinate support: MGRS, RT90, geocentric ECEF XYZ.
- Drawing/import: circles, circle segments, rectangles, squares, coordinate points; import vector graphics and coordinate lists; evaluate RT90 support.

## Future Enhancements
- Integrate live wind/temperature feeds (e.g., balloon launches) for refined Mach and wind correction.
- Expose wind-correction and path-generation logic as a CLI/API module for external systems.
- Incorporate accuracy targets into automated testing (±0.1 m horizontal, ±1 m vertical between segment endpoints).
