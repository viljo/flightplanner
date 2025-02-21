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
        self.t0_marker: QgsLineString =  self.__add_t0_marker(path)
        length: float = self.main_line.length()
        self.path = path

        if path.get_active_path():
            total_duration = path.duration()
            self.__apply_addons__(total_duration, length, path.get_active_path())
            self.__add_time_markers__(total_duration, length, path.get_active_path()[0].addon.value)

    def features(self) -> list[QgsFeature]:
        """Return all the features for this track."""
        features = []

        # Main centerline
        feature_fields = QgsFields()
        feature_fields.append(QgsField(TrackSymbolizer.FEATURE_TYPE, QVariant.String))
        feature_fields.append(QgsField(TrackSymbolizer.TIMESTAMP_FIELD, QVariant.Double))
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
        d = path.get_active_path()[0].addon.value * 2 if path.get_active_path() else 50

        perp_heading = math.atan2(path.R[1, 0], path.R[1, 1]) + math.radians(90)

        x0, y0 = path.initial_position[0][0], path.initial_position[1][0]
        x1 = x0 + d * math.cos(perp_heading)
        y1 = y0 + d * math.sin(perp_heading)
        x2 = x0 - d * math.cos(perp_heading)
        y2 = y0 - d * math.sin(perp_heading)

        return QgsLineString([QgsPoint(x1, y1), QgsPoint(x2, y2)])

    def __apply_addons__(self, total_duration:int, total_length: float, events: list[FlightEvent]) -> None:
        """
        Apply addons to the track.

        Args:
            total_duration (int): The total duration of the track.
            total_length (float): The total length of the track.
            events (list[FlightEvent]): The list of FlightEvent objects representing the events on the track.
        """
        feature_fields = QgsFields()
        feature_fields.append(QgsField(TrackSymbolizer.FEATURE_TYPE, QVariant.String))
        for event in events:
            feature = QgsFeature(feature_fields)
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
            feature[TrackSymbolizer.FEATURE_TYPE] = TrackSymbolizer.CATEGORY_ADDON
            feature.setGeometry(event.addon.apply(substring))
            self.addons.append(feature)

    def __add_time_markers__(self, duration: int, length: float, width: float) -> None:
        """
        Add a time markers to the track.

        Args:
            duration (int): The duration of the track.
            length (float): The length of the track.
            width (float): The width of the track.
        """

        MINOR_RANGE = 10
        MAJOR_RANGE = 30

        def isMajorLine(d: int) -> bool:
            return d>0 and d % MAJOR_RANGE == 0 or d == MINOR_RANGE

        def label_text(i) -> int:
            """
            Generate label text based on the distance to t0.
            """
            distance_to_t0 = i
            if abs(distance_to_t0) <= MINOR_RANGE:
                return distance_to_t0
            return (MAJOR_RANGE if distance_to_t0 > 0 else -MAJOR_RANGE) * (abs(distance_to_t0) - MINOR_RANGE)

        def label_index(t0: int) -> int:
            label = 0
            if t0 > 0:
                for i in range(0,t0):
                    if i < MINOR_RANGE:
                        label -=1
                    elif i % MAJOR_RANGE == 0:
                        label -=1
            return label

        points = [self.main_line.interpolatePoint(length * (d/duration)) for d in range(0, duration + 1)]
        fields = QgsFields()
        fields.append(QgsField(TrackSymbolizer.FEATURE_TYPE, QVariant.String))
        fields.append(QgsField(TrackSymbolizer.TIMESTAMP_FIELD, QVariant.Double))

        # Find t0 intersection point
        t0_index = int(self.main_line.indexOf(
                                    QgsPoint(
                                        self.path.initial_position[0, 0],
                                        self.path.initial_position[1, 0],
                                        self.path.initial_position[2, 0]
                                    )
                                ) // 10) # FIXME: dt from events! #92

        # Add markers in both directions
        l_index = label_index(t0_index)
        for i, current_point in enumerate(points):
            distance_to_t0 = abs(i - t0_index)
            d = width * 4 if isMajorLine(distance_to_t0) else width

            # Skip small markers except for every 10th
            if distance_to_t0 > MINOR_RANGE:
                if distance_to_t0 % MAJOR_RANGE != 0:
                    continue

            next_point = points[i+1] if i < len(points)-1 else points[i-1]

            assert next_point is not None
            assert current_point is not None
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
            marker_end_points = [
                QgsPointXY(current_point.x() - perp_x, current_point.y() - perp_y),
                QgsPointXY(current_point.x() + perp_x, current_point.y() + perp_y)
            ]
            feature = QgsFeature(fields)
            feature.setGeometry(QgsGeometry.fromPolylineXY(marker_end_points))
            text = label_text(l_index)
            feature[TrackSymbolizer.TIMESTAMP_FIELD] = text
            # Add marker line to the track
            if isMajorLine(distance_to_t0):
                feature[TrackSymbolizer.FEATURE_TYPE] = TrackSymbolizer.CATEGORY_MAJOR_TIME_MARKER
                self.major_time_markers.append(feature)
            else:
                feature[TrackSymbolizer.FEATURE_TYPE] = TrackSymbolizer.CATEGORY_MINOR_TIME_MARKER
                self.minor_time_markers.append(feature)
            l_index += 1

    def render(self, layer: QgsVectorLayer) -> None:
        """
        Render the track on the given layer.
        Args:
            layer (QgsVectorLayer): The layer to render the track on.
        """
        symbolizer = TrackSymbolizer()
        symbolizer.symbolize_layer(layer, self.features())
