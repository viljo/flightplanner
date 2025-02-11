import math
from qgis.core import (QgsGeometry,
                        QgsPoint,
                        QgsPointXY,
                        Qgis,
                        QgsLineString,
                        QgsVectorLayer
                        )
from FlightPath import FlightPath
from FlightPath.FlightEvent import FlightEvent
from FlightPath.TrackSymbolizer import TrackSymbolizer


class Track():
    """
    A class representing a track in a flight path.

    It provides methods for adding points to the track,
    calculating the length of the track, and converting
    the track to a QgsLineString object.
    """

    def __init__(self, path: FlightPath):
        """
        Initialize a new Track object.

        :param path: The FlightPath object to create the track from.
        """
        self.main_line = path.as_linestring()
        self.addons = QgsGeometry()
        self.time_markers = QgsGeometry()
        self.t0_marker =  self.__add_t0_marker(path)
        length = self.main_line.length()
        if path.get_active_path():
            total_duration = path.duration()
            self.__apply_addons__(total_duration, length, path.get_active_path())
            self.__add_time_markers__(total_duration, length, path.get_active_path()[0].addon.value)
        # self.__add_labels(event)

    def geometries(self) -> list[QgsGeometry]:
        """Return the track as a QgsGeometry object."""
        return [
                QgsGeometry.fromPolyline(self.main_line.points()),
                QgsGeometry.fromPolyline(self.t0_marker.points()),
                self.addons, self.time_markers
            ]
        #)

    def as_linestring(self) -> QgsLineString:
        """Return the track as a QgsLineString object."""
        return self.main_line

    def __add_t0_marker(self, path: FlightPath) -> QgsLineString:
        """Add a marker at the t0 position."""
        d = path.get_active_path()[0].addon.value * 2 if path.get_active_path() else 50

        perp_heading = math.atan2(path.R[1, 0], path.R[1, 1]) + math.radians(90)

        x0, y0 = path.initial_position[0][0], path.initial_position[1][0]
        x1 = x0 + d * math.cos(perp_heading)
        y1 = y0 + d * math.sin(perp_heading)
        x2 = x0 - d * math.cos(perp_heading)
        y2 = y0 - d * math.sin(perp_heading)

        return QgsLineString([QgsPoint(x1, y1), QgsPoint(x2, y2)])


    def __add_labels__(self, event: FlightEvent):
        """
        Add labels to the track.

        Args:
            event (FlightEvent): The FlightEvent to add labels for.
        """
        duration = event.duration()
        length = self.main_line.length()
        points = [self.main_line.interpolate(length * (d/duration)).asPoint() for d in range(1, duration + 1)]
        for i, point in enumerate(points):
            text = f"-{i}"
            label_geometry = QgsGeometry.fromPointXY(QgsPointXY(point.x(), point.y()))
            label_geometry.addText(text)
            # Add label to the track geometry
            self.main_line.addGeometry(label_geometry)

    def __apply_addons__(self, total_duration:int, total_length: float, events: list[FlightEvent]):
        """
        Apply addons to the track.

        Args:
            total_duration (int): The total duration of the track.
            total_length (float): The total length of the track.
            events (list[FlightEvent]): The list of FlightEvent objects representing the events on the track.
        """
        addons = []
        for event in events:
            # Calculate exact proportions based on time segments
            if not event.isActive:
                continue
            # Calculate proportions based on time segments
            start_proportion = event.start_time / total_duration
            end_proportion = event.end_time / total_duration

            # Convert proportions to distances along geometry
            start_distance = total_length * start_proportion
            end_distance = total_length * end_proportion
            substring = QgsGeometry.fromPolyline(self.main_line.curveSubstring(start_distance, end_distance))
            addons.append(event.addon.apply(substring))
        self.addons = QgsGeometry.collectGeometry(addons)

    def __add_time_markers__(self, duration: int, length: float, width: float):
        """
        Add a time markers to the track.

        Args:
            duration (int): The duration of the track.
            length (float): The length of the track.
            width (float): The width of the track.
        """
        points = [self.main_line.interpolatePoint(length * (d/duration)) for d in range(1, duration + 1)]
        for i in range(0, len(points)-1):
            # Get direction vector between current and next point
            d = width
            if i > 10:
                if i % 30 != 0:
                    continue
                d = width * 4

            current_point = points[i]
            next_point = points[i+1]
            assert current_point and next_point
            dx = next_point.x() - current_point.x()
            dy = next_point.y() - current_point.y()

            # Calculate perpendicular vector
            perp_x = -dy
            perp_y = dx

            # Normalize and scale
            length = (perp_x**2 + perp_y**2)**0.5
            perp_x = (perp_x/length) * d
            perp_y = (perp_y/length) * d

            # Create perpendicular marker line
            marker_line = QgsLineString([
                QgsPoint(current_point.x() - perp_x, current_point.y() - perp_y),
                QgsPoint(current_point.x() + perp_x, current_point.y() + perp_y)
            ])
            # Add marker line to the track
            self.time_markers.addPart(marker_line, Qgis.GeometryType.Line)

    def render(self, layer: QgsVectorLayer) -> None:
        """
        Render the track on the given layer.
        """
        # feature = QgsFeature()
        layer.startEditing()
        # track_geometries = self.geometries()
        symbolizer = TrackSymbolizer(layer)
        symbolizer.set_features(self.geometries())
        layer.setRenderer(symbolizer.renderer)

        # Commit changes to save edits
        layer.commitChanges()

        layer.updateExtents()
        layer.triggerRepaint()
