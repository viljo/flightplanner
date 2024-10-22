
from qgis.core import QgsCompoundCurve, QgsCurve, QgsLineString, QgsFeature, QgsVectorLayer, QgsPoint, QgsPointXY, QgsProject, QgsGeometry, QgsTextAnnotation, QgsRendererCategory, QgsCategorizedSymbolRenderer, QgsSymbol, QgsFeatureRenderer
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtGui import QTextDocument
from qgis.PyQt.QtCore import QPointF, QSizeF
from qgis.core import QgsVertexId
import math
class TurnDirection(IntEnum):
    NONE = 0
    LEFT = 1
    RIGHT = 2

class CurveData():
    """Data class to store curve data."""
    def __init__(self, speed: float, start_time: int, end_time:int, banking_angle: float, dir: TurnDirection, heading: float):
        assert 0 < speed < 150.0, f"Speed ({speed})must be in [0..5.0]"
        assert start_time >= 0, "Start time must be grater than, or equal to, zero"
        assert end_time > start_time, "End time must be after start time"
        assert 0 <= banking_angle <= 60, f"banking_angle ({banking_angle}) must be in [0..60]"
        assert -math.pi < heading <= 2 * math.pi, f"Heading ({heading}) must be in radians"
        self.speed = speed
        self.start_time = start_time
        self.end_time = end_time
        self.banking_angle = math.radians(banking_angle)
        self.heading = heading
        self.direction = dir

    def duration(self):
        """Calculate the duration of the segment."""
        assert self.end_time > self.start_time, "End time must be greater than start time."
        return self.end_time - self.start_time
    
    def radius(self):
        """Calculate the radius of curvature of the curve."""
        assert self.direction != TurnDirection.NONE, "Direction must be left or right."
        g = 9.81
        return self.speed**2 / (g * math.tan(self.banking_angle))
        
    def length(self):
        """Calculate the length of the curve."""
        if self.direction == TurnDirection.NONE:
            return self.duration() * self.speed
        else:
            return self.duration() * self.speed / self.radius()
        
    def delta_phi(self):
        """Calculate the change in heading after the curve."""
        assert self.direction != TurnDirection.NONE, "Direction must be left or right."
        g = 9.81
        return g * math.tan(self.banking_angle) * self.duration() / self.speed

    """
    Calculate the end point of a segment based on the start point, duration, speed, and angle.

    Parameters:
    start_point (QgsPoint): The start point of the segment.
    speed (float): The speed of the segment. Must be positive.
    duration (float): The duration of the segment.
    angle (float): The banking angle. If 0, the segment is a straight line.
    heading (float): The heading of the segment in radians.

    Returns:
    QgsPoint: The calculated end point of the segment.

    float: The new heading after the curve.
    """
    assert speed > 0, "Speed must be positive."
    distance = duration * speed
    new_heading = heading
    if math.isclose(angle, 0):
        # Straight line
        # Calculate the end point based on the heading
        if 0 <= heading < math.pi / 2:
            # heading ne 
            end_x = start_point.x() + distance * math.cos(heading)
            end_y = start_point.y() + distance * math.sin(heading)
        elif math.pi / 2 <= heading < math.pi:
            # heading nw
            end_x = start_point.x() + distance * math.cos(-heading)
            end_y = start_point.y() + distance * math.sin(heading)
        elif math.pi <= heading <= 3 * math.pi / 2:
            # heading sw
            end_x = start_point.x() + distance * math.cos(heading)
            end_y = start_point.y() + distance * math.sin(heading)
        else:
            # heading se
            end_x = start_point.x() + distance * math.cos(heading)
            end_y = start_point.y() - distance * math.sin(heading)
    else:
        # Curve
        g = 9.81 # acceleration due to gravity
        # Calculate the end point considering the heading and banking angle
        radius = speed**2 / (g * math.tan(abs(angle)))  # radius of curvature
        delta_theta = distance / radius  # angle subtended by the curve
        new_heading = heading + math.radians(delta_theta)
        print(f"{delta_theta = } {math.sin(new_heading) = }, {math.cos(new_heading) = }")
        # Calculate the new heading after the curve
        if is_left_turn(angle):
            # Calculate the end point using the new heading
            end_x = start_point.x() + radius * (math.sin(math.radians(angle)) + math.sin(new_heading))
            end_y = start_point.y() - radius * (math.cos(math.radians(angle)) - math.cos(new_heading))
        else:
            end_x = start_point.x() - radius * (math.sin(math.radians(angle)) + math.sin(new_heading))
            end_y = start_point.y() + radius * (math.cos(math.radians(angle)) - math.cos(new_heading))

    print(f"{is_left_turn(angle) = } {end_x = } {end_y = } {new_heading = }")  
    return QgsPoint(end_x, end_y), new_heading
    
def calculate_curve(start_point: QgsPoint, speed: float, duration: float, angle: float, heading: float) -> tuple[QgsCurve, float]:
    """
    Calculate the curve of a segment based on the start point, duration, speed, and angle.
    Parameters:
    start_point (QgsPoint): The start point of the segment.
    speed (float): The speed of the segment. Must be positive.
    duration (float): The duration of the segment.
    angle (float): The banking angle. If 0, the segment is a straight line.
    heading (float): The heading of the segment in radians.

    Returns:
    QgsCurve: The calculated curve of the segment.

    float: The new heading after the curve.
    """
    # Create the curve
    assert speed > 0, "Speed must be positive."
    end_point, new_heading = calculate_end_point(start_point, speed, duration, angle, heading)
    curve = QgsLineString([start_point, end_point])

    return curve, new_heading

class LineSegment():
    def __init__(self, start_time: int, end_time: int, curve: QgsCurve, speed: float, angle:float):
        self.curve = curve
        self.start_time = start_time
        self.end_time = end_time
        self.speed = speed
        self.angle = angle

    def length(self) -> float:
        """Calculate the length of the segment."""
        return self.curve.length()

    def duration(self) -> float:
        """Calculate the duration of the segment."""
        return self.end_time - self.start_time

    def interpolate(self, t: int) -> QgsPoint:
        """Interpolate a point along the segment based on time."""
        distance = (t - self.start_time)
        p = self.curve.interpolatePoint(distance)
        print(f"{distance = } {t = } {self.start_time = } {self.end_time = }{p = }, {self.curve.length() = }")
        return p

    def update_end_point(self, new_end_point: QgsPoint):
        """
        Update the end point and adjust the duration based on the new end point.
        
        Parameters:
        new_end_point (QgsPoint): The new end point of the segment.
        """
        self.end_point = new_end_point
        self.end_time = self.start_time + self.length() / self.speed

    def __repr__(self) -> str:
        return (f"LineSegment(start_time={self.start_time}, end_time={self.end_time},\n"
                f"curve={self.curve},\nspeed={self.speed}, angle={self.angle})")

class TimeScaleLine():
    def __init__(self, line: QgsCurve, color: QColor = QColor("blue"), initial_speed: float = 1.0):
        """
        Initialize the TimeScaleLine.

        Parameters:
        line (QgsCurve): The initial line geometry.
        color (QColor): The color for ticks and annotations.
        initial_speed (float): The initial speed for the segments.
        """

        self.color = color
        self.initial_speed = initial_speed
        self.segments: list[LineSegment] = []
        
        self.current_speed = initial_speed
        self.heading = 0.0
        # Calculate the initial heading. Is assumed to be a straight line
        self.heading = math.atan2(line.endPoint().y() - line.startPoint().y(), line.endPoint().x() - line.startPoint().x())

        # Initialize with the initial line segment
        self.add_segment(0, int(line.length() / initial_speed), line.startPoint(), 0.0)

        # Create a vector layer to hold the line and ticks
        self.layer = QgsVectorLayer("LineString?crs=EPSG:4326", "TimeScaleLine", "memory")
        self.provider = self.layer.dataProvider()

        # Add the main line feature
        self.update_main_line()

        # Add tick features
        self.add_ticks()

        # Add the layer to the project
        QgsProject.instance().addMapLayer(self.layer)
    
    def add_segment(self, start_time: int, end_time: int, start_point: QgsPoint, angle: float):
        """
        Add a new segment to the line, ensuring segments are ordered by time and handle overlaps.

        Parameters:
        start_time (int): The start time of the segment.
        end_time (int): The end time of the segment.
        start_point (QgsPoint): The start point of the segment.
        angle (float): The angle of the curve. If 0, the segment is a straight line.
        """
        duration = end_time - start_time
        # Calculate the end point and curve of the segment
        curve, new_heading = calculate_curve(start_point, self.current_speed, duration, angle, self.heading)
        new_segment = LineSegment(start_time, end_time, curve, self.current_speed, angle)

        # Merge segments if needed
        merged_segments = []
        if not self.segments:
            merged_segments.append(new_segment)
        else:
            for segment in self.segments:
                if  start_time == segment.start_time and end_time == segment.end_time:
                    # Replace the existing segment
                    merged_segments.append(new_segment)
                    self.heading = new_heading
                elif segment.start_time < start_time and segment.end_time > end_time:
                    # Split the existing segment into two
                    merged_segments.append(LineSegment(
                        segment.start_time, start_time,
                        QgsLineString([segment.curve.startPoint(), new_segment.curve.startPoint()]),
                        segment.speed, segment.angle
                    ))
                    merged_segments.append(new_segment)
                    merged_segments.append(LineSegment(
                        int(end_time), int(segment.end_time),
                        QgsLineString([curve.endPoint(), segment.curve.endPoint()]),
                        segment.speed, segment.angle
                    ))
                    self.heading = new_heading + segment.angle
                elif segment.start_time < start_time and segment.end_time <= end_time:
                    # Modify the end of the existing segment
                    merged_segments.append(LineSegment(
                        segment.start_time, start_time,
                        segment.curve, segment.speed, segment.angle
                    ))
                    merged_segments.append(new_segment)
                    self.heading = new_heading + segment.angle
                elif segment.start_time >= start_time and segment.end_time > end_time:
                    # Modify the start of the existing segment
                    merged_segments.append(new_segment)
                    merged_segments.append(LineSegment(
                        int(end_time), int(segment.end_time),
                        QgsLineString([curve.endPoint(), segment.curve.endPoint()]),
                        segment.speed, segment.angle
                    ))
                    self.heading = new_heading + segment.angle
                else:
                    # Overlaps completely, replace with the new segment
                    merged_segments.append(new_segment)
                    self.heading = new_heading

        # Insert the new segment and sort by start_time
        self.segments = merged_segments
        self.segments.sort(key=lambda seg: seg.start_time)

        # Update subsequent segments if needed
        self._update_subsequent_segments()

    def modify_segment(self, index: int, start_time: int, end_time: int, angle: float):
        """
        Modify an existing segment and adjust subsequent segments.

        Parameters:
        index (int): The index of the segment to modify.
        start_time (int): The new start time of the segment.
        end_time (int): The new end time of the segment.
        angle (float): The new angle of the curve. If 0, the segment is a straight line.
        """
        if index < 0 or index >= len(self.segments):
            raise IndexError("Segment index out of range.")

        segment = self.segments[index]
        start_point = segment.curve.startPoint()

        # Remove the existing segment
        self.segments.pop(index)

        # Add the modified segment
        self.add_segment(start_time, end_time, start_point, angle)

        # Redraw the line and ticks
        self.provider.deleteFeatures([feature.id() for feature in self.layer.getFeatures()])
        self.update_main_line()
        self.add_ticks()

    def _update_subsequent_segments(self):
        """Update subsequent segments to ensure continuity."""
        for i in range(len(self.segments) - 1):
            if self.segments[i].curve.endPoint() != self.segments[i + 1].curve.startPoint():
                # Adjust the start point of the next segment
                # self.segments[i + 1].curve.moveVertex(QgsVertexId(0,0), self.segments[i].curve.endPoint())
                print(f"{self.segments[i] =} {self.segments[i + 1] =}")
                self.segments[i + 1].curve, self.heading = calculate_curve(self.segments[i].curve.endPoint(), self.segments[i + 1].speed, self.segments[i + 1].duration(), self.segments[i + 1].angle, self.heading)
                self.segments[i + 1].start_time = int(self.segments[i].end_time)
                self.segments[i + 1].end_time = int(self.segments[i].end_time + self.segments[i + 1].duration())
                # print(f"{self.segments[i + 1].curve = } {self.heading = }")
                # self.segments[i + 1].start_time = self.segments[i].end_time

            # if self.segments[i].end_time > self.segments[i + 1].start_time:
            #     self.segments[i + 1].start_time = int(self.segments[i].end_time)
            #     end_point, self.heading = self.calculate_end_point(
            #         self.segments[i].curve.endPoint(),
            #         self.segments[i + 1].end_time - self.segments[i + 1].start_time,
            #         self.segments[i + 1].angle,  # Assuming straight line for subsequent segments
            #         self.heading)
            #     self.segments[i + 1].curve = QgsLineString([self.segments[i].curve.endPoint(), end_point])

    def time_to_length(self, t: int) -> float:
        """
        Convert a time value to length along the line.

        Parameters:
        t (int): The time value.

        Returns:
        float: The length along the line corresponding to the time value.
        """
        length = 0
        for segment in self.segments:
            if segment.start_time <= t <= segment.end_time:
                length += segment.interpolate(t).distance(segment.curve.startPoint())
                break
            else:
                length += segment.length()
        return length

    def get_point_at_time(self, t: int) -> QgsPoint | None:
        """
        Get a QgsPoint at a specified time along the line.

        Parameters:
        t (int): The time value.

        Returns:
        QgsPoint: The point along the line corresponding to the time value.
        None: If the time value is outside the range of the line.
        """

        for segment in self.segments:
            if segment.start_time <= t <= segment.end_time:
                return segment.interpolate(t)
        return None

    def get_tangent_at_time(self, t: int, epsilon: float = 1e-6) -> tuple[float, float]:
        """
        Get the tangent direction at a specific time along the line.

        Parameters:
        t (int): The time value.
        epsilon (float): A small value to calculate the derivative.

        Returns:
        tuple[float, float]: The tangent direction as a tuple (dx, dy).
        """
        point1 = self.get_point_at_time(t)
        point2 = self.get_point_at_time(t + epsilon)
        if point2 == None:
            # can't move past last point in the line. try using negative epsilon
            point2 = self.get_point_at_time(t - epsilon)

        if point1 is None or point2 is None:
            return math.nan, math.nan
        
        dx = point2.x() - point1.x()
        dy = point2.y() - point1.y()
        return dx, dy

    def get_tick_interval(self, t: int) -> int:
        """
        Get the tick interval based on the time, using a progressive scale.

        Parameters:
        t (int): The time value.

        Returns:
        int: The tick interval.
        """
        if t < 10:
            return 1
        return 30

    def update_main_line(self):
        """Update the main line feature in the vector layer."""
        line = QgsLineString()
        for segment in self.segments:
            line.addVertex(segment.curve.startPoint())
            line.addVertex(segment.curve.endPoint())
        feature = QgsFeature()
        feature.setGeometry(line)
        feature.setAttributes([0])  # Attribute to identify main line
        self.provider.addFeatures([feature])

    def add_ticks(self):
        """Add tick features to the vector layer."""
        current_time = 0
        while current_time <= self.segments[-1].end_time:
            tick_interval = self.get_tick_interval(current_time)
            point = self.get_point_at_time(current_time)
            if point is None:
                raise ValueError(f"There is no point at {current_time}")

            tangent = self.get_tangent_at_time(current_time)
            if tangent[0] is math.nan or tangent[1] is math.nan:
                raise ValueError(f"Could not find a tangent of time {current_time}")
            perpendicular = (-tangent[1], tangent[0])
            norm = math.sqrt(perpendicular[0]**2 + perpendicular[1]**2)
            perpendicular = (perpendicular[0] / norm, perpendicular[1] / norm)
            tick = QgsLineString()
            tick.addVertex(QgsPoint(point.x() + perpendicular[0] * -5, point.y() + perpendicular[1] * -5))
            tick.addVertex(QgsPoint(point.x() + perpendicular[0] * 5, point.y() + perpendicular[1] * 5))
            tick_feature = QgsFeature()
            tick_feature.setGeometry(tick)
            tick_feature.setAttributes([1])  # Attribute to identify tick
            self.provider.addFeatures([tick_feature])

            # Add label as a text annotation
            annotation = QgsTextAnnotation()
            text_document = QTextDocument(f'{int(current_time)}s')
            annotation.setDocument(text_document)
            annotation.setMapPosition(QgsPointXY(point.x(), point.y()))
            annotation.setFrameSizeMm(QSizeF(10, 10))
            annotation.setFrameOffsetFromReferencePointMm(QPointF(0, 10))
            QgsProject.instance().annotationManager().addAnnotation(annotation)

            current_time += tick_interval

    def add_curve(self, start_time: int, end_time: int, angle: float):
        """
        Add a curve to the main line based on the start time, end time, and angle.

        Parameters:
        start_time (int): The start time of the curve.
        end_time (int): The end time of the curve.
        angle (float): The angle of the curve.
        """

        start_point = self.get_point_at_time(start_time)
        if start_point is None:
            raise ValueError(f"Could not find a point in the line for time {start_time}")

        self.add_segment(start_time, end_time, start_point, angle)

        # Adjust subsequent segments
        self._update_subsequent_segments()

        self.provider.deleteFeatures([feature.id() for feature in self.layer.getFeatures()])
        self.update_main_line()
        # self.add_ticks()

    def set_speed(self, speed: float):
        """
        Set the speed for all subsequent segments.

        Parameters:
        speed (float): The new speed for subsequent segments.
        """
        self.current_speed = speed

    def render(self, context, layer):
        """
        Render the line and ticks on the map canvas.

        Parameters:
        context: The rendering context.
        layer: The layer to render.
        """

        # Define symbols for the main line and ticks
        main_line_symbol = QgsSymbol.defaultSymbol(self.layer.geometryType())
        main_line_symbol.setColor(QColor("white"))

        tick_symbol = QgsSymbol.defaultSymbol(self.layer.geometryType())
        tick_symbol.setColor(self.color)

        # Create categories for the renderer
        categories = [
            QgsRendererCategory(0, main_line_symbol, "Main Line"),
            QgsRendererCategory(1, tick_symbol, "Ticks")
        ]

        # Create the categorized renderer
        renderer = QgsCategorizedSymbolRenderer("type", categories)
        self.layer.setRenderer(renderer)

        context.mapCanvas().refresh()

    def __repr__(self) -> str:
        return (f"TimeScaleLine(color={self.color.name()}, initial_speed={self.initial_speed},\n"
                f"segments={self.segments})")
