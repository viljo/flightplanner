
from qgis.core import QgsCurve, QgsLineString, QgsFeature, QgsVectorLayer, QgsPoint, QgsPointXY, QgsProject, QgsTextAnnotation, QgsRendererCategory, QgsCategorizedSymbolRenderer, QgsSymbol
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtGui import QTextDocument
# from qgis.PyQt.QtWidgets import QMenuBar, QMainWindow, QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFormLayout, QLineEdit, QCheckBox, QDockWidget, QTableWidget, QListWidget, QHeaderView, QAbstractScrollArea, QButtonGroup
# from qgis.PyQt.QtCore import Qt, QRect, pyqtSignal
from qgis.PyQt.QtCore import QPointF, QSizeF
import math
from .curve_calculations import calculate_curve
from enum import IntEnum
from .FlightEvent import FlightEvent


class FlightPath:
    def __init__(self, position=None, events=None):
        self.position = position
        self.events: list[FlightEvent] = []
        if events:
            for event in events:
                self.add_event(event)

    def __insert_event(self, event: FlightEvent):
        if len(self.events) == 0:
            # First event in the path
            self.events.append(event)
            return

        assert event.end_time <= self.events[-1].end_time, "Event end time must be before the next event"
        assert event.start_time >= self.events[0].start_time, "Event start time must be after the previous event"

        merged_events = []
        # Insert event in sorted order
        for existing_event in self.events:
            if event.start_time == existing_event.start_time and event.end_time == existing_event.end_time:
                # Replace existing event
                merged_events.append(event)
            elif event.start_time == existing_event.start_time:
                # Check end time
                if event.end_time < existing_event.end_time:
                    # Split existing event
                    # existing_event.start_time = event.end_time
                    merged_events.append(FlightEvent(existing_event.start_time, event.start_time, existing_event.dt, existing_event.rotation_matrix))
                    merged_events.append(FlightEvent(event.end_time, existing_event.end_time, existing_event.dt, existing_event.rotation_matrix))  
                else:
                    # Extend existing event
                    merged_events.append(FlightEvent(event.end_time, existing_event.end_time, existing_event.dt, existing_event.rotation_matrix))
            elif event.end_time == existing_event.end_time:
                # Check start time
                if event.start_time > existing_event.start_time:
                    # Split existing event
                    merged_events.append(FlightEvent(existing_event.start_time, event.start_time, existing_event.dt, existing_event.rotation_matrix))
                    merged_events.append(FlightEvent(existing_event.end_time, event.end_time, existing_event.dt, existing_event.rotation_matrix))
                else:
                    # Extend existing event
                    merged_events.append(FlightEvent(existing_event.start_time, event.start_time, existing_event.dt, existing_event.rotation_matrix))
            elif event.start_time > existing_event.start_time and event.end_time < existing_event.end_time:
                # Split existing event
                merged_events.append(FlightEvent(existing_event.start_time, event.start_time, existing_event.dt, existing_event.rotation_matrix))
                merged_events.append(event)
                merged_events.append(FlightEvent(event.end_time, existing_event.end_time, existing_event.dt, existing_event.rotation_matrix))
            else:
                merged_events.append(event)
        self.events = merged_events

    def add_event(self, event: FlightEvent):
        self.__insert_event(event)

    def get_path(self) -> list[FlightEvent]:
        """Build the path by applying transformations from each active event"""
        path = []
        for event in self.events:
            if event.active:
                # Calculate segment based on event parameters
                # This is a placeholder; you would add more complex logic here
                path.append(event)
        return path

# class LineSegment():
#     def __init__(self, curve: QgsCurve, curve_params: FlightEvent):
#         self.curve = curve
#         self.curve_params = curve_params


#     def length(self) -> float:
#         """Calculate the length of the segment."""
#         assert self.curve_params.length() == self.curve.length(), "Curve length and CurveData length must match."
#         return self.curve.length()


#     def interpolate(self, t: int) -> QgsPoint | None:
#         """Interpolate a point along the segment based on time."""
#         distance = (t - self.curve_params.start_time) / self.curve_params.speed
#         # print(f"{t = }, {self.curve_params.start_time = }, {self.curve_params.speed = }, {distance = } {self.curve =}")
#         return self.curve.interpolatePoint(distance)

#     def update_end_point(self, new_end_point: QgsPoint):
#         """
#         Update the end point and adjust the duration based on the new end point.
        
#         Parameters:
#         new_end_point (QgsPoint): The new end point of the segment.
#         """
#         self.end_point = new_end_point
#         self.curve_params.duration = int(self.length() / self.curve_params.speed)

#     def __repr__(self) -> str:
#         return f"LineSegment(cd={self.curve_params}.\ncurve=[{self.curve.startPoint()}, {self.curve.endPoint()}])"

# class FlightPath():
#     def __init__(self, line: QgsCurve, color: QColor = QColor("blue"), initial_speed: float = 1.0):
#         """
#         Initialize the FlightPath.

#         Parameters:
#         line (QgsCurve): The initial line geometry.
#         color (QColor): The color for ticks and annotations.
#         initial_speed (float): The initial speed for the segments.
#         """

#         self.color = color
#         self.initial_speed = initial_speed
#         self.segments: list[LineSegment] = []
        
#         self.current_speed = initial_speed
#         self.heading = 0.0
#         # Calculate the initial heading. Is assumed to be a straight line
#         self.heading = math.atan2(line.endPoint().y() - line.startPoint().y(), line.endPoint().x() - line.startPoint().x())
#         # Initialize with the initial line segment
#         self.add_segment(line.startPoint(), FlightEvent(initial_speed, 0, int(line.length() / initial_speed), 0.0, FlightEvent.Direction.NONE, self.heading))

#         # Create a vector layer to hold the line and ticks
#         self.layer = QgsVectorLayer(f"LineString", "FlightPath", "memory")
#         self.provider = self.layer.dataProvider()

#         # Add the main line feature
#         self.update_main_line()

#         # Add tick features
#         self.add_ticks()

#         # Add the layer to the project
#         QgsProject.instance().addMapLayer(self.layer)
    
#     def add_segment(self, start_point: QgsPoint, cp: FlightEvent):
#         """
#         Add a new segment to the line, ensuring segments are ordered by time and handle overlaps.

#         Parameters:
#         start_point (QgsPoint): The start point of the segment.
#         cd (CurveData): The curve data for the segment.
#         """
#         # Calculate the end point and curve of the segment
#         curve, new_heading = calculate_curve(start_point, cp)
#         new_segment = LineSegment(curve, cp)

#         # Merge segments if needed
#         merged_segments = []
#         if not self.segments:
#             merged_segments.append(new_segment)
#         else:
#             # TODO: start_time of next should depend on current end_time or start_time + duration. __update_subsequent_segments should not be needed. Neither should sorting.
#             for segment in self.segments:
#                 if cp.start_time == segment.curve_params.start_time and cp.end_time() < segment.curve_params.end_time():
#                     new_cp = FlightEvent(segment.curve_params.speed, segment.curve_params.start_time, cp.duration, math.degrees(segment.curve_params.banking_angle), segment.curve_params.direction, segment.curve_params.heading)
#                     curve, new_heading = calculate_curve(segment.curve.startPoint(), new_cp)
#                     merged_segments.append(LineSegment(curve, new_cp))
#                 elif cp.start_time == segment.curve_params.start_time and cp.duration == segment.curve_params.duration:
#                     merged_segments.append(new_segment)

#                 elif cp.start_time > segment.curve_params.start_time:
#                     new_cp = FlightEvent(segment.curve_params.speed, segment.curve_params.start_time, cp.start_time - segment.curve_params.start_time, math.degrees(segment.curve_params.banking_angle), segment.curve_params.direction, segment.curve_params.heading)
#                     curve, new_heading = calculate_curve(segment.curve.startPoint(), new_cp)
#                     merged_segments.append(LineSegment(curve, new_cp))

#                     new_cp = FlightEvent(cp.speed, cp.start_time, cp.duration, math.degrees(cp.banking_angle), cp.direction, new_heading)
#                     curve, new_heading = calculate_curve(curve.endPoint(), new_cp)
#                     merged_segments.append(LineSegment(curve, new_cp))

                
#                 if cp.end_time() < segment.curve_params.end_time():
#                     new_cp = FlightEvent(segment.curve_params.speed, segment.curve_params.start_time, cp.duration, math.degrees(segment.curve_params.banking_angle), segment.curve_params.direction, segment.curve_params.heading)
#                     new_curve, new_heading = calculate_curve(curve.endPoint(), new_cp)
#                     new_segment = LineSegment(new_curve, new_cp)
#                     merged_segments.append(new_segment)

#                     new_cp = FlightEvent(segment.curve_params.speed, cp.end_time(), segment.curve_params.end_time() - cp.end_time(), math.degrees(cp.banking_angle), cp.direction, new_heading)
#                     new_curve, new_heading = calculate_curve(new_segment.curve.endPoint(), new_cp)
#                     new_segment = LineSegment(new_curve, new_cp)
#                     merged_segments.append(new_segment)
                
#                 self.heading = new_heading

#         # Insert the new segment and sort by start_time
#         self.segments = merged_segments
#         self.segments.sort(key=lambda seg: seg.curve_params.start_time)

#         # Update subsequent segments if needed
#         # print(f"pre update: {self.segments}")
#         self._update_subsequent_segments()
#         print(f"post update: {self.segments}")

#     def modify_segment(self, index: int, start_time: int, duration: int, banking_angle: float, dir: FlightEvent.Direction):
#         """
#         Modify an existing segment and adjust subsequent segments.

#         Parameters:
#         index (int): The index of the segment to modify.
#         start_time (int): The new start time of the segment.
#         duration (int): The new end time of the segment.
#         banking_angle (float): The new banking_angle of the curve in degrees
#         dir (TurnDirection): The new direction of the curve.
#         """
#         if index < 0 or index >= len(self.segments):
#             raise IndexError("Segment index out of range.")

#         segment = self.segments[index]
#         start_point = segment.curve.startPoint()

#         # Remove the existing segment
#         self.segments.pop(index)

#         # Add the modified segment
#         self.add_segment(start_point, FlightEvent(self.current_speed, start_time, duration, banking_angle, dir, self.heading))

#         # Redraw the line and ticks
#         self.provider.deleteFeatures([feature.id() for feature in self.layer.getFeatures()])
#         self.update_main_line()
#         self.add_ticks()

#     def _update_subsequent_segments(self):
#         """Update subsequent segments to ensure continuity."""
#         for i in range(len(self.segments) - 1):
#             s0 = self.segments[i]
#             s1 = self.segments[i + 1]

#             if  s0.curve_params.end_time() <= s1.curve_params.start_time:
#                 s1.curve_params = FlightEvent(s1.curve_params.speed, s0.curve_params.end_time(), s1.curve_params.duration, math.degrees(s1.curve_params.banking_angle), s1.curve_params.direction, s1.curve_params.heading)
#                 s1.curve, self.heading = calculate_curve(s0.curve.endPoint(), s1.curve_params)

#     def time_to_length(self, t: int) -> float:
#         """
#         Convert a time value to length along the line.

#         Parameters:
#         t (int): The time value.

#         Returns:
#         float: The length along the line corresponding to the time value.
#         """
#         length = 0
#         for segment in self.segments:
#             if segment.curve_params.start_time <= t <= segment.curve_params.end_time():
#                 length += segment.interpolate(t).distance(segment.curve.startPoint())
#                 break
#             else:
#                 length += segment.length()
#         return length

#     def get_point_at_time(self, t: int) -> QgsPoint | None:
#         """
#         Get a QgsPoint at a specified time along the line.

#         Parameters:
#         t (int): The time value.

#         Returns:
#         QgsPoint: The point along the line corresponding to the time value.
#         None: If the time value is outside the range of the line.
#         """

#         for segment in self.segments:
#             if segment.curve_params.start_time <= t <= segment.curve_params.end_time():
#                 return segment.interpolate(t)
#         return None

#     def get_tangent_at_time(self, t: int, epsilon: float = 1e-6) -> tuple[float, float] | None:
#         """
#         Get the tangent direction at a specific time along the line.

#         Parameters:
#         t (int): The time value.
#         epsilon (float): A small value to calculate the derivative.

#         Returns:
#         tuple[float, float]: The tangent direction as a tuple (dx, dy).
#         """
#         point1 = self.get_point_at_time(t)
#         point2 = self.get_point_at_time(t + epsilon)
#         if point2 == None:
#             # can't move past last point in the line. try using negative epsilon
#             point2 = self.get_point_at_time(t - epsilon)

#         if point1 is None or point2 is None:
#             return None
        
#         dx = point2.x() - point1.x()
#         dy = point2.y() - point1.y()
#         return dx, dy

#     def get_tick_interval(self, t: int) -> int:
#         """
#         Get the tick interval based on the time, using a progressive scale.

#         Parameters:
#         t (int): The time value.

#         Returns:
#         int: The tick interval.
#         """
#         if t < 10:
#             return 1
#         return 30

#     def update_main_line(self):
#         """Update the main line feature in the vector layer."""
#         line = QgsLineString()
#         for segment in self.segments:
#             line.addVertex(segment.curve.startPoint())
#             line.addVertex(segment.curve.endPoint())
#         feature = QgsFeature()
#         feature.setGeometry(line)
#         feature.setAttributes([0])  # Attribute to identify main line
#         self.provider.addFeatures([feature])

#     def add_ticks(self):
#         """Add tick features to the vector layer."""
#         current_time = 0
#         while current_time <= self.segments[-1].curve_params.end_time():
#             tick_interval = self.get_tick_interval(current_time)
#             point = self.get_point_at_time(current_time)
#             if point is None:
#                 raise ValueError(f"There is no point at {current_time}")

#             tangent = self.get_tangent_at_time(current_time)
#             if tangent is None:
#                 raise ValueError(f"Could not find a tangent of time {current_time}")
#             perpendicular = (-tangent[1], tangent[0])
#             norm = math.sqrt(perpendicular[0]**2 + perpendicular[1]**2)
#             perpendicular = (perpendicular[0] / norm, perpendicular[1] / norm)
#             tick = QgsLineString()
#             tick.addVertex(QgsPoint(point.x() + perpendicular[0] * -5, point.y() + perpendicular[1] * -5))
#             tick.addVertex(QgsPoint(point.x() + perpendicular[0] * 5, point.y() + perpendicular[1] * 5))
#             tick_feature = QgsFeature()
#             tick_feature.setGeometry(tick)
#             tick_feature.setAttributes([1])  # Attribute to identify tick
#             self.provider.addFeatures([tick_feature])

#             # Add label as a text annotation
#             annotation = QgsTextAnnotation()
#             text_document = QTextDocument(f'-{int(current_time)}s')
#             annotation.setDocument(text_document)
#             annotation.setMapPosition(QgsPointXY(point))
#             annotation.setFrameSizeMm(QSizeF(10, 10))
#             annotation.setFrameOffsetFromReferencePointMm(QPointF(0, 10))
#             QgsProject.instance().annotationManager().addAnnotation(annotation)

#             current_time += tick_interval

#     def add_curve(self, start_time: int, duration: int, banking_angle: float, dir: FlightEvent.Direction):
#         """
#         Add a curve to the main line based on the start time, end time banking angle and a direction.

#         Parameters:
#         start_time (int): The start time of the curve.
#         duration (int): The end time of the curve.
#         banking_angle (float): The banking_angle of the curve in degrees
#         dir (TurnDirection): The direction of the curve.
#         """
#         cd = FlightEvent(self.current_speed, start_time, duration, banking_angle, dir, self.heading)
#         self.__add_curve_with_curve_data(cd)

#     def __add_curve_with_curve_data(self, cd: FlightEvent):
#         """
#         Add a curve to the main line based on the curve data.

#         Parameters:
#         cd (CurveData): The curve data for the curve.
#         """
#         start_point = self.get_point_at_time(cd.start_time)
#         if start_point is None:
#             raise ValueError(f"Could not find a point in the line for time {cd.start_time}")

#         self.add_segment(start_point, cd)

#         self.provider.deleteFeatures([feature.id() for feature in self.layer.getFeatures()])
#         self.update_main_line()
#         self.add_ticks()

#     def set_speed(self, speed: float):
#         """
#         Set the speed for all subsequent segments.

#         Parameters:
#         speed (float): The new speed for subsequent segments.
#         """
#         self.current_speed = speed

#     def render(self, context, layer):
#         """
#         Render the line and ticks on the map canvas.

#         Parameters:
#         context: The rendering context.
#         layer: The layer to render.
#         """

#         # Define symbols for the main line and ticks
#         main_line_symbol = QgsSymbol.defaultSymbol(self.layer.geometryType())
#         main_line_symbol.setColor(QColor("white"))

#         tick_symbol = QgsSymbol.defaultSymbol(self.layer.geometryType())
#         tick_symbol.setColor(self.color)

#         # Create categories for the renderer
#         categories = [
#             QgsRendererCategory(0, main_line_symbol, "Main Line"),
#             QgsRendererCategory(1, tick_symbol, "Ticks")
#         ]

#         # Create the categorized renderer
#         renderer = QgsCategorizedSymbolRenderer("type", categories)
#         self.layer.setRenderer(renderer)

#         context.mapCanvas().refresh()

#     def get_flight_event(self, point: QgsPoint) -> FlightEvent | None:
#         """
#         Get the curve data for a point on the line.

#         Parameters:
#         point (QgsPoint): The point on the line.

#         Returns:
#         CurveData: The curve data for the segment at the point or None if not found.

#         Note:
#         The first segment containing the point is returned.
#         """
#         for segment in self.segments:
#             for t in range(segment.curve_params.start_time, segment.curve_params.end_time()):
#                 interpolated_point = segment.interpolate(t)
#                 if point.distance(interpolated_point) < 1:
#                     return segment.curve_params
#         return None

#     def __repr__(self) -> str:
#         return (f"TimeScaleLine(color={self.color.name()}, initial_speed={self.initial_speed},\n"
#                 f"segments={self.segments})")
