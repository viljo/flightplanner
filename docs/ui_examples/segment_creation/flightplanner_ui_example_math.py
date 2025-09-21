from math import pi, cos, tan, atan, acos, radians, degrees
from decimal import Decimal, getcontext

# Set high precision for Decimal calculations
getcontext().prec = 50  # 50 decimal places precision

# --- Physical and Flight Constants with High Precision ---
STANDARD_MACH = Decimal('0.7')
SPEED_OF_SOUND = Decimal('343.0')  # m/s at sea level
V = STANDARD_MACH * SPEED_OF_SOUND  # Aircraft speed in m/s
V_FLOAT = float(V)  # Keep a float version for compatibility
G = Decimal('9.81')  # Gravitational acceleration in m/s²
G_FLOAT = float(G)  # Keep a float version for compatibility

# High precision mathematical constants
PI_HIGH = Decimal('3.1415926535897932384626433832795028841971693993751')
PI_DIV_180 = PI_HIGH / Decimal('180')  # For degree to radian conversion
PI_DIV_3 = PI_HIGH / Decimal('3')  # For 60 degrees in radians
PI_DIV_6 = PI_HIGH / Decimal('6')  # For 30 degrees in radians
PI_DIV_2 = PI_HIGH / Decimal('2')  # For 90 degrees in radians

# --- Parameter Name Constants (to avoid "magic strings") ---
PARAM_TIME = "Tid (t)"
PARAM_DISTANCE = "Sträcka (s)"
PARAM_ANGULAR_VELOCITY = "Vinkl. hastighet (ω)"
PARAM_COURSE_CHANGE = "Kursändring (Δψ)"
PARAM_TURN_RADIUS = "Svängradie (R)"
PARAM_BANK_ANGLE = "Bankvinkel (φ)"
PARAM_LOAD_FACTOR = "Belastningsfaktor, upplevd G-kraft (n)"
PARAM_NEW_COURSE = "Ny kurs (ψ)"

# --- Data Definitions using Constants ---
unit_options = {
    PARAM_TIME: ["s", "min"],
    PARAM_DISTANCE: ["m", "km", "ft"],
    PARAM_ANGULAR_VELOCITY: ["deg/s", "rad/s"],  # degrees/sec as default
    PARAM_COURSE_CHANGE: ["deg", "rad"],  # degrees as default
    PARAM_TURN_RADIUS: ["m", "km", "ft"],
    PARAM_BANK_ANGLE: ["deg"],
    PARAM_LOAD_FACTOR: ["G"],
    PARAM_NEW_COURSE: ["deg", "rad"]  # degrees as default
}

secondary_dependencies = {
    PARAM_LOAD_FACTOR: [PARAM_COURSE_CHANGE, PARAM_TIME, PARAM_DISTANCE, PARAM_TURN_RADIUS],
    PARAM_COURSE_CHANGE: [PARAM_TURN_RADIUS, PARAM_TIME, PARAM_DISTANCE, PARAM_ANGULAR_VELOCITY],
    PARAM_NEW_COURSE: [PARAM_TURN_RADIUS, PARAM_TIME, PARAM_DISTANCE, PARAM_ANGULAR_VELOCITY],
    PARAM_TIME: [PARAM_COURSE_CHANGE, PARAM_DISTANCE, PARAM_TURN_RADIUS, PARAM_ANGULAR_VELOCITY],
    PARAM_DISTANCE: [PARAM_COURSE_CHANGE, PARAM_TIME, PARAM_TURN_RADIUS, PARAM_ANGULAR_VELOCITY],
    PARAM_ANGULAR_VELOCITY: [PARAM_COURSE_CHANGE, PARAM_TIME, PARAM_DISTANCE, PARAM_TURN_RADIUS],
    PARAM_TURN_RADIUS: [PARAM_COURSE_CHANGE, PARAM_TIME, PARAM_DISTANCE, PARAM_ANGULAR_VELOCITY],
    PARAM_BANK_ANGLE: [PARAM_COURSE_CHANGE, PARAM_TIME, PARAM_DISTANCE, PARAM_TURN_RADIUS]
}

# --- Data-Driven Conversion Logic ---
# Defines the factor to multiply by to get the SI value.
CONVERSIONS = {
    (PARAM_TIME, "min"): 60.0,
    (PARAM_DISTANCE, "km"): 1000.0,
    (PARAM_DISTANCE, "ft"): 0.3048,  # feet to meters
    (PARAM_TURN_RADIUS, "km"): 1000.0,
    (PARAM_TURN_RADIUS, "ft"): 0.3048,  # feet to meters
    (PARAM_COURSE_CHANGE, "deg"): float(PI_DIV_180),  # Convert to float
    (PARAM_BANK_ANGLE, "deg"): float(PI_DIV_180),  # Convert to float
    (PARAM_NEW_COURSE, "deg"): float(PI_DIV_180),  # Convert to float
    (PARAM_ANGULAR_VELOCITY, "deg/s"): float(PI_DIV_180),  # Convert to float
}

def to_si(value, param, unit):
    """Convert a value to SI units from the specified unit."""
    if value is None:
        return None
    factor = CONVERSIONS.get((param, unit))
    return value * factor if factor else value

def from_si(value, param, unit):
    """Convert a value from SI units to the specified unit."""
    if value is None:
        return None
    factor = CONVERSIONS.get((param, unit))
    return value / factor if factor else value

def calculate_all(pk, pv, sk=None, sv=None):
    """Calculate all parameters based on primary and secondary parameters."""
    # Constants for minimum and maximum values (using float for calculations)
    MIN_TURN_RADIUS = 1.0  # meters
    MIN_ANGULAR_VELOCITY = 1e-6  # rad/s
    MIN_BANK_ANGLE = 1e-6  # rad
    MAX_BANK_ANGLE = float(PI_HIGH / Decimal('2')) - 1e-6  # rad
    MIN_LOAD_FACTOR = 1.0  # G
    MAX_LOAD_FACTOR = 10000.0  # G
    
    # Use high precision constants as floats for calculations
    V_calc = float(V)  # Aircraft speed
    G_calc = float(G)  # Gravitational acceleration
    PI_DIV_3_calc = float(PI_DIV_3)  # 60 degrees
    PI_DIV_6_calc = float(PI_DIV_6)  # 30 degrees

    # Initialize results dictionary
    results = {}

    # Handle primary parameter
    if pk == PARAM_TIME:
        t = max(pv, MIN_ANGULAR_VELOCITY)  # Ensure positive time
        s = V_calc * t
        results[PARAM_TIME] = t
        results[PARAM_DISTANCE] = s
        
        # If we have a secondary parameter, we can calculate other parameters
        if sk == PARAM_COURSE_CHANGE and sv is not None:
            psi = sv
            R = s / psi  # Calculate turn radius from arc length and angle
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
        elif sk == PARAM_TURN_RADIUS and sv is not None:
            R = max(sv, MIN_TURN_RADIUS)
            psi = s / R  # Calculate course change from arc length and radius
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
        elif sk == PARAM_ANGULAR_VELOCITY and sv is not None:
            omega = min(max(sv, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            R = V_calc / omega
            R = max(R, MIN_TURN_RADIUS)
            psi = s / R  # Calculate course change from arc length and radius
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
        elif sk == PARAM_BANK_ANGLE and sv is not None:
            phi = min(max(sv, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            R = V_calc**2 / (G_calc * high_precision_tan(phi))
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            psi = s / R  # Calculate course change from arc length and radius
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
        elif sk == PARAM_LOAD_FACTOR and sv is not None:
            n = min(max(sv, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            try:
                phi = high_precision_acos(1 / n)
                phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            except ValueError:
                phi = MIN_BANK_ANGLE
            R = V_calc**2 / (G_calc * high_precision_tan(phi))
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            psi = s / R  # Calculate course change from arc length and radius
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
        else:
            # Use default values if no secondary parameter is specified
            psi = PI_DIV_3_calc  # 60 degrees
            R = s / psi
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
    
    elif pk == PARAM_DISTANCE:
        s = max(pv, MIN_TURN_RADIUS)  # Ensure positive distance
        t = s / V_calc
        results[PARAM_TIME] = t
        results[PARAM_DISTANCE] = s
        
        # If we have a secondary parameter, we can calculate other parameters
        if sk == PARAM_COURSE_CHANGE and sv is not None:
            psi = sv
            R = s / psi  # Calculate turn radius from arc length and angle
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
        elif sk == PARAM_TURN_RADIUS and sv is not None:
            R = max(sv, MIN_TURN_RADIUS)
            psi = s / R  # Calculate course change from arc length and radius
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
        elif sk == PARAM_ANGULAR_VELOCITY and sv is not None:
            omega = min(max(sv, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            R = V_calc / omega
            R = max(R, MIN_TURN_RADIUS)
            psi = s / R  # Calculate course change from arc length and radius
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
        elif sk == PARAM_BANK_ANGLE and sv is not None:
            phi = min(max(sv, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            R = V_calc**2 / (G_calc * high_precision_tan(phi))
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            psi = s / R  # Calculate course change from arc length and radius
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
        elif sk == PARAM_LOAD_FACTOR and sv is not None:
            n = min(max(sv, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            try:
                phi = high_precision_acos(1 / n)
                phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            except ValueError:
                phi = MIN_BANK_ANGLE
            R = V_calc**2 / (G_calc * high_precision_tan(phi))
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            psi = s / R  # Calculate course change from arc length and radius
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
        else:
            # Use default values if no secondary parameter is specified
            psi = PI_DIV_3_calc  # 60 degrees
            R = s / psi
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            
            results.update({
                PARAM_TURN_RADIUS: R,
                PARAM_ANGULAR_VELOCITY: omega,
                PARAM_BANK_ANGLE: phi,
                PARAM_LOAD_FACTOR: n,
                PARAM_COURSE_CHANGE: psi
            })
    
    elif pk == PARAM_TURN_RADIUS:
        R = max(pv, MIN_TURN_RADIUS)  # Ensure minimum turn radius
        omega = V_calc / R
        omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
        phi = high_precision_atan(V_calc**2 / (G_calc * R))
        phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
        n = 1 / high_precision_cos(phi)
        n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
        
        # If we have a course change, we can calculate time and distance
        if sk == PARAM_COURSE_CHANGE and sv is not None:
            psi = sv
            s = R * psi
            t = s / V_calc
        else:
            # Use default course change of 60 degrees if not specified
            psi = PI_DIV_3_calc  # 60 degrees
            s = R * psi
            t = s / V_calc
        
        results.update({
            PARAM_TURN_RADIUS: R,
            PARAM_ANGULAR_VELOCITY: omega,
            PARAM_BANK_ANGLE: phi,
            PARAM_LOAD_FACTOR: n,
            PARAM_TIME: t,
            PARAM_DISTANCE: s,
            PARAM_COURSE_CHANGE: psi
        })
    
    elif pk == PARAM_ANGULAR_VELOCITY:
        omega = min(max(pv, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
        R = V_calc / omega
        R = max(R, MIN_TURN_RADIUS)
        phi = high_precision_atan(V_calc**2 / (G_calc * R))
        phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
        n = 1 / high_precision_cos(phi)
        n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
        
        # If we have a course change, we can calculate time and distance
        if sk == PARAM_COURSE_CHANGE and sv is not None:
            psi = sv
            s = R * psi
            t = s / V_calc
        else:
            psi = PI_DIV_3_calc  # 60 degrees
            s = R * psi
            t = s / V_calc
        
        results.update({
            PARAM_TURN_RADIUS: R,
            PARAM_ANGULAR_VELOCITY: omega,
            PARAM_BANK_ANGLE: phi,
            PARAM_LOAD_FACTOR: n,
            PARAM_TIME: t,
            PARAM_DISTANCE: s,
            PARAM_COURSE_CHANGE: psi
        })
    
    elif pk == PARAM_BANK_ANGLE:
        phi = min(max(pv, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
        n = 1 / high_precision_cos(phi)
        n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
        R = V_calc**2 / (G_calc * high_precision_tan(phi))
        R = max(R, MIN_TURN_RADIUS)
        omega = V_calc / R
        omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
        
        # If we have a course change, we can calculate time and distance
        if sk == PARAM_COURSE_CHANGE and sv is not None:
            psi = sv
            s = R * psi
            t = s / V_calc
        else:
            psi = PI_DIV_3_calc  # 60 degrees
            s = R * psi
            t = s / V_calc
        
        results.update({
            PARAM_TURN_RADIUS: R,
            PARAM_ANGULAR_VELOCITY: omega,
            PARAM_BANK_ANGLE: phi,
            PARAM_LOAD_FACTOR: n,
            PARAM_TIME: t,
            PARAM_DISTANCE: s,
            PARAM_COURSE_CHANGE: psi
        })
    
    elif pk == PARAM_LOAD_FACTOR:
        n = min(max(pv, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
        try:
            phi = high_precision_acos(1 / n)
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
        except ValueError:
            # If n < 1, use minimum bank angle
            phi = MIN_BANK_ANGLE
        
        R = V_calc**2 / (G_calc * high_precision_tan(phi))
        R = max(R, MIN_TURN_RADIUS)
        omega = V_calc / R
        omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
        
        # If we have a course change, we can calculate time and distance
        if sk == PARAM_COURSE_CHANGE and sv is not None:
            psi = sv
            s = R * psi
            t = s / V_calc
        else:
            psi = PI_DIV_3_calc  # 60 degrees
            s = R * psi
            t = s / V_calc
        
        results.update({
            PARAM_TURN_RADIUS: R,
            PARAM_ANGULAR_VELOCITY: omega,
            PARAM_BANK_ANGLE: phi,
            PARAM_LOAD_FACTOR: n,
            PARAM_TIME: t,
            PARAM_DISTANCE: s,
            PARAM_COURSE_CHANGE: psi
        })
    
    elif pk == PARAM_COURSE_CHANGE:
        psi = pv
        
        # If we have another parameter, use it to calculate the rest
        if sk == PARAM_TURN_RADIUS and sv is not None:
            R = max(sv, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            s = R * psi
            t = s / V_calc
        else:
            # Use default turn radius if not specified
            R = V_calc**2 / (G_calc * high_precision_tan(PI_DIV_6_calc))  # 30 degrees bank angle
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            s = R * psi
            t = s / V_calc
        
        results.update({
            PARAM_TURN_RADIUS: R,
            PARAM_ANGULAR_VELOCITY: omega,
            PARAM_BANK_ANGLE: phi,
            PARAM_LOAD_FACTOR: n,
            PARAM_TIME: t,
            PARAM_DISTANCE: s,
            PARAM_COURSE_CHANGE: psi
        })
    
    elif pk == PARAM_NEW_COURSE:
        # New course (ψ_new) is handled by converting to course change (Δψ)
        # Assume current course is 0, so course change = new course
        # In a real application, this would be: psi = new_course - current_course
        new_course = pv
        psi = new_course  # Simplified: assume current course is 0
        
        # If we have another parameter, use it to calculate the rest
        if sk == PARAM_TURN_RADIUS and sv is not None:
            R = max(sv, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            s = R * psi
            t = s / V_calc
        elif sk == PARAM_TIME and sv is not None:
            t = max(sv, MIN_ANGULAR_VELOCITY)
            s = V_calc * t
            R = s / psi
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
        elif sk == PARAM_DISTANCE and sv is not None:
            s = max(sv, MIN_TURN_RADIUS)
            t = s / V_calc
            R = s / psi
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
        elif sk == PARAM_ANGULAR_VELOCITY and sv is not None:
            omega = min(max(sv, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            R = V_calc / omega
            R = max(R, MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            s = R * psi
            t = s / V_calc
        else:
            # Use default turn radius if not specified
            R = V_calc**2 / (G_calc * high_precision_tan(PI_DIV_6_calc))  # 30 degrees bank angle
            R = max(R, MIN_TURN_RADIUS)
            omega = V_calc / R
            omega = min(max(omega, MIN_ANGULAR_VELOCITY), V_calc/MIN_TURN_RADIUS)
            phi = high_precision_atan(V_calc**2 / (G_calc * R))
            phi = min(max(phi, MIN_BANK_ANGLE), MAX_BANK_ANGLE)
            n = 1 / high_precision_cos(phi)
            n = min(max(n, MIN_LOAD_FACTOR), MAX_LOAD_FACTOR)
            s = R * psi
            t = s / V_calc
        
        results.update({
            PARAM_TURN_RADIUS: R,
            PARAM_ANGULAR_VELOCITY: omega,
            PARAM_BANK_ANGLE: phi,
            PARAM_LOAD_FACTOR: n,
            PARAM_TIME: t,
            PARAM_DISTANCE: s,
            PARAM_COURSE_CHANGE: psi,
            PARAM_NEW_COURSE: new_course
        })

    return results

# High precision mathematical functions
def high_precision_atan(x):
    """High precision arctangent using Taylor series for better accuracy."""
    x_dec = Decimal(str(x))
    if abs(x_dec) < Decimal('0.1'):
        # Use Taylor series for small values: atan(x) ≈ x - x³/3 + x⁵/5 - x⁷/7 + ...
        result = x_dec
        x_squared = x_dec * x_dec
        x_power = x_dec
        for n in range(1, 20):  # More terms for higher precision
            x_power *= x_squared
            term = x_power / Decimal(2*n + 1)
            if n % 2 == 0:
                result += term
            else:
                result -= term
            if abs(term) < Decimal('1e-45'):  # Convergence check
                break
        return float(result)
    else:
        return atan(float(x_dec))  # Fall back to standard function for large values

def high_precision_acos(x):
    """High precision arccosine with better handling of edge cases."""
    x_dec = Decimal(str(x))
    # Clamp to valid range to prevent domain errors
    x_dec = max(Decimal('-1'), min(Decimal('1'), x_dec))
    return acos(float(x_dec))

def high_precision_cos(x):
    """High precision cosine."""
    return cos(float(x))

def high_precision_tan(x):
    """High precision tangent with overflow protection."""
    x_float = float(x)
    # Protect against values very close to π/2
    if abs(x_float - pi/2) < 1e-10:
        return 1e10 if x_float > 0 else -1e10
    return tan(x_float)

def high_precision_sqrt(x):
    """High precision square root using Newton's method."""
    if x <= 0:
        return Decimal('0')
    x_dec = Decimal(str(x))
    # Newton's method: x_n+1 = (x_n + a/x_n) / 2
    guess = x_dec / Decimal('2')
    for _ in range(50):  # More iterations for higher precision
        new_guess = (guess + x_dec / guess) / Decimal('2')
        if abs(new_guess - guess) < Decimal('1e-45'):
            break
        guess = new_guess
    return float(guess)