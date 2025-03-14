import math

from qgis.core import (QgsGeometry,
                       QgsPoint,
                       QgsPointXY,
                       QgsLineString,
                       QgsVectorLayer,
                       QgsFeature,
                       QgsField,
                       QgsFields)
from qgis.PyQt.QtCore import QVariant
from FlightPath import FlightPath
from FlightPath.FlightEvent import FlightEvent
from FlightPath.TrackSymbolizer import TrackSymbolizer


class Track():
    """
    A class representing a track in a flight path.

    Creates QgsFeatures from the FlightPath and FlightEvent objects.
    Uses `TrackSymbolizer` to renderer track onto a layer.
    """

    def __init__(self, path: FlightPath):
        """
        Initialize a new Track object.

        :param path: The FlightPath object to create the track from.
        """
        self.main_line: QgsLineString = path.as_linestring()
        self.addons: list[QgsFeature] = []
        self.major_time_markers: list[QgsFeature] = []
        self.minor_time_markers: list[QgsFeature] = []
        self.t0_marker: QgsLineString = self.__add_t0_marker(path)
        length: float = self.main_line.length()
        self.path = path

        if path.get_active_path():
            total_duration = path.duration()
            self.__apply_addons__(total_duration, length,
                                  path.get_active_path())
            self.__add_time_markers__(length, path)

    def features(self) -> list[QgsFeature]:
        """Return all the features for this track."""
        features = []

        # Main centerline
        feature_fields = QgsFields()
        feature_fields.append(
            QgsField(TrackSymbolizer.FEATURE_TYPE, QVariant.String))
        feature_fields.append(
            QgsField(TrackSymbolizer.TIMESTAMP_FIELD, QVariant.Double))
        feature = QgsFeature(feature_fields)
        feature.setGeometry(QgsGeometry(self.main_line))
        feature[TrackSymbolizer.FEATURE_TYPE] = TrackSymbolizer.CATEGORY_MAIN
        features.append(feature)

        # T0 marker
        feature = QgsFeature(feature_fields)
        feature.setGeometry(QgsGeometry(self.t0_marker))
        feature[TrackSymbolizer.FEATURE_TYPE] = TrackSymbolizer.CATEGORY_T0
        features.append(feature)

        features.extend(self.addons)
        features.extend(self.major_time_markers)
        features.extend(self.minor_time_markers)

        return features

    def as_linestring(self) -> QgsLineString:
        """Return the track as a QgsLineString object."""
        return self.main_line

    def __add_t0_marker(self, path: FlightPath) -> QgsLineString:
        """Add a marker at the t0 position."""
        d = path.get_active_path()[0].addon.value * \
            2 if path.get_active_path() else 50

        perp_heading = math.atan2(
            path.R[1, 0], path.R[1, 1]) + math.radians(90)

        x0, y0 = path.initial_position[0][0], path.initial_position[1][0]
        x1 = x0 + d * math.cos(perp_heading)
        y1 = y0 + d * math.sin(perp_heading)
        x2 = x0 - d * math.cos(perp_heading)
        y2 = y0 - d * math.sin(perp_heading)

        return QgsLineString([QgsPoint(x1, y1), QgsPoint(x2, y2)])

    def __apply_addons__(self, total_duration: int, total_length: float, events: list[FlightEvent]) -> None:
        """
        Apply addons to the track.

        Args:
            total_duration (int): The total duration of the track.
            total_length (float): The total length of the track.
            events (list[FlightEvent]): The list of FlightEvent objects representing the events on the track.
        """
        feature_fields = QgsFields()
        feature_fields.append(
            QgsField(TrackSymbolizer.FEATURE_TYPE, QVariant.String))
        for event in events:
            feature = QgsFeature(feature_fields)
            # Calculate exact proportions based on time segments
            if not event.isActive:
                continue
            if event.addon.option == FlightEvent.AddOn.Option.NONE:
                continue
            # Calculate proportions based on time segments
            start_proportion = event.start_time / total_duration
            end_proportion = event.end_time / total_duration

            # Convert proportions to distances along geometry
            start_distance = total_length * start_proportion
            end_distance = total_length * end_proportion
            substring = QgsGeometry.fromPolyline(
                self.main_line.curveSubstring(start_distance, end_distance))
            feature[TrackSymbolizer.FEATURE_TYPE] = TrackSymbolizer.CATEGORY_ADDON
            feature.setGeometry(event.addon.apply(substring))
            self.addons.append(feature)

    def __add_time_markers__(self, length: float, path: FlightPath) -> None:
        """
        Add time markers to the track based on event durations.

        Args:
            length (float): The length of the track
            path (FlightPath): The flight path object
        """
        MAJOR_INTERVAL = 30  # seconds before and after t0
        T0_RANGE = 10  # seconds before and after t0

        def is_major_marker(seconds: int) -> bool:
            return (seconds % MAJOR_INTERVAL == 0 or seconds == T0_RANGE)

        def is_minor_marker(seconds: int) -> bool:
            """
            Return True if the given seconds represent a minor marker, False otherwise.

            Args:
                seconds (int): The value of seconds to check. Should be and absolute value.
            """
            return seconds < T0_RANGE

        def is_marker(seconds: int) -> bool:
            if seconds <= 0:
                return False
            return is_major_marker(seconds) or is_minor_marker(seconds)

        def add_marker_at_position(position: float, timestamp: int):
            """
            Add a marker at the given position with the given timestamp.
            """

            def calculate_marker_width(default_width: int):
                """
                Calculate the width of the marker based on the event's addon value.

                Warning:
                    This function uses Python's global scope polution as a feature.
                """
                marker_width = default_width if event.addon.option is FlightEvent.AddOn.Option.NONE else event.addon.width()
                marker_width *= 4 if is_major_marker(abs(timestamp)) else 1
                return marker_width

            def calculate_marker_endpoints(position: float) -> list[QgsPointXY]:
                current_point = self.main_line.interpolatePoint(position)
                assert current_point is not None

                if position <= 0:
                    position += 0.1
                else:
                    position -= 0.1
                next_point = self.main_line.interpolatePoint(position)
                assert next_point is not None

                marker_width = calculate_marker_width(50)

                dx = current_point.x() - next_point.x()
                dy = current_point.y() - next_point.y()

                perp_x = -dy
                perp_y = dx
                length_perp = (perp_x**2 + perp_y**2)**0.5
                perp_x = (perp_x/length_perp) * marker_width
                perp_y = (perp_y/length_perp) * marker_width

                return [
                    QgsPointXY(current_point.x() - perp_x,
                               current_point.y() - perp_y),
                    QgsPointXY(current_point.x() + perp_x,
                               current_point.y() + perp_y)
                ]

            def add_feature_at_timestamp(timestamp: int, marker_points: list[QgsPointXY]):
                feature = QgsFeature(fields)
                feature.setGeometry(QgsGeometry.fromPolylineXY(marker_points))
                feature[TrackSymbolizer.TIMESTAMP_FIELD] = str(timestamp)
                if is_major_marker(abs(timestamp)):
                    feature[TrackSymbolizer.FEATURE_TYPE] = TrackSymbolizer.CATEGORY_MAJOR_TIME_MARKER
                    self.major_time_markers.append(feature)
                else:
                    feature[TrackSymbolizer.FEATURE_TYPE] = TrackSymbolizer.CATEGORY_MINOR_TIME_MARKER
                    self.minor_time_markers.append(feature)

            marker_points = calculate_marker_endpoints(position)

            add_feature_at_timestamp(timestamp, marker_points)

        def add_markers_for_event(event: FlightEvent):
            """
            Add a markers for the given event.
            """

            def add_marker_at_timestamp(timestamp: int):
                if not is_marker(abs(timestamp)):
                    return
                position = start_distance + event_length * \
                    (seconds / event_duration)

                add_marker_at_position(position, timestamp)

            event_start_proportion = (
                event.start_time - offset_time) / path_duration
            event_duration = event.duration()
            event_length = length * (event_duration / path_duration)
            start_distance = length * event_start_proportion

            for seconds in range(event_duration):
                add_marker_at_timestamp(seconds + event.start_time)

        fields = QgsFields()
        fields.append(QgsField(TrackSymbolizer.FEATURE_TYPE, QVariant.String))
        fields.append(
            QgsField(TrackSymbolizer.TIMESTAMP_FIELD, QVariant.Double))

        path_duration = path.duration()
        offset_time = path.get_active_path()[0].start_time
        # Process events
        for event in path.get_active_path():
            add_markers_for_event(event)

    def render(self, layer: QgsVectorLayer) -> None:
        """
        Render the track on the given layer.
        Args:
            layer (QgsVectorLayer): The layer to render the track on.
        """
        symbolizer = TrackSymbolizer()
        symbolizer.symbolize_layer(layer, self.features())
