import math
from operator import ne
from qgis.core import (QgsGeometry,
                        QgsPoint,
                        QgsPointXY,
                        Qgis,
                        QgsLineString,
                        QgsGeometryUtils
                        )
from FlightPath import FlightPath
from FlightPath.FlightEvent import FlightEvent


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

    def as_geometry(self) -> QgsGeometry:
        """Return the track as a QgsGeometry object."""
        return QgsGeometry.collectGeometry(
            [
                QgsGeometry.fromPolyline(self.main_line.points()),
                QgsGeometry.fromPolyline(self.t0_marker.points()),
                self.addons, self.time_markers
            ]
        )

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

        points = [self.main_line.interpolatePoint(length * (d/duration)) for d in range(0, duration + 1)]

        # Find t0 intersection point
        t0_point = QgsGeometryUtils.closestPoint(self.main_line, self.t0_marker.interpolatePoint(self.t0_marker.length() / 2))

        # Find closest point index to t0
        t0_index = min(range(len(points)), key=lambda i: points[i].distance(t0_point))

        current_point = points[0]
        next_point = points[1]
        assert current_point is not None, "Current point is None"
        assert next_point is not None, "Next point is None"
        dx = next_point.x() - current_point.x()
        dy = next_point.y() - current_point.y()

        # Calculate perpendicular vector
        perp_x = -dy
        perp_y = dx

        # Normalize and scale
        length = (perp_x**2 + perp_y**2)**0.5
        perp_x = (perp_x/length)
        perp_y = (perp_y/length)

        # Add markers in both directions
        for i, current_point in enumerate(points):
            # Calculate marker size
            d = width * 4 if abs(i - t0_index) % 30 == 0 else width

            # Skip small markers except for every 10th
            if abs(i - t0_index) > 10 and abs(i - t0_index) % 30 != 0:
                continue

            next_point = points[i+1] if i < len(points)-1 else points[i-1]

            assert next_point is not None
            assert current_point is not None

            # Create perpendicular marker line
            marker_line = QgsLineString([
                QgsPoint(current_point.x() - perp_x * d, current_point.y() - perp_y * d),
                QgsPoint(current_point.x() + perp_x * d, current_point.y() + perp_y * d)
            ])
            self.time_markers.addPart(marker_line, Qgis.GeometryType.Line)
