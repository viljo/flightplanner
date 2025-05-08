from enum import Enum


############ SPATIAL ##################

class SpatialUnit(Enum):
    KM = 'km'
    MILE = 'mile'
    FOOT = 'foot'
    NAUTICAL_MILE = 'nautical_mile'


def convert_to_meters(value, unit: SpatialUnit):
    """
    Convert distance from various units to meters.

    Args:
        value (float): The distance value to be converted.
        unit (SpatialUnit): The unit of the input distance.

    Returns:
        float: The distance in meters.
    """
    if unit == SpatialUnit.KM:
        return value * 1000
    elif unit == SpatialUnit.MILE:
        return value * 1609.34
    elif unit == SpatialUnit.FOOT:
        return value * 0.3048
    elif unit == SpatialUnit.NAUTICAL_MILE:
        return value * 1852
    else:
        raise ValueError("Unsupported unit. Please use a valid SpatialUnit.")


############ VELOCITY ##################

class VelocityUnit(Enum):
    KMH = 'km/h'
    MPH = 'mph'
    FTS = 'ft/s'
    KN = 'kn'


def convert_to_meters_per_second(value, unit: VelocityUnit):
    """
    Convert velocity from various units to meters per second.

    Args:
        value (float): The velocity value to be converted.
        unit (VelocityUnit): The unit of the input velocity.

    Returns:
        float: The velocity in meters per second.
    """
    if unit == VelocityUnit.KMH:
        # 1 km/h is equal to 0.27778 m/s
        return value * 0.27778
    elif unit == VelocityUnit.MPH:
        # 1 mph is equal to 0.44704 m/s
        return value * 0.44704
    elif unit == VelocityUnit.FTS:
        # 1 ft/s is equal to 0.3048 m/s
        return value * 0.3048
    elif unit == VelocityUnit.KN:
        # 1 knot is equal to 0.51444 m/s
        return value * 0.51444
    else:
        raise ValueError("Unsupported unit. Please use a valid VelocityUnit.")


def speed_of_sound_at_altitude(altitude_m: float) -> float:
    """
    Estimate the speed of sound at a given altitude in meters.
    This is a rough approximation based on the International Standard Atmosphere.

    Args:
        altitude_m (float): Altitude in meters.

    Returns:
        float: Speed of sound in meters per second.
    """
    # Constants
    sea_level_speed_of_sound = 343  # m/s at sea level
    sea_level_temperature = 288.15  # Kelvin
    temperature_lapse_rate = -0.0065  # Kelvin/meter (up to 11 km)
    tropopause_altitude = 11000  # meters

    # Calculate temperature at altitude
    if altitude_m <= tropopause_altitude:
        temperature_at_altitude = sea_level_temperature + \
            temperature_lapse_rate * altitude_m
    else:
        # Above the tropopause, the temperature is assumed constant for simplicity
        temperature_at_altitude = sea_level_temperature + \
            temperature_lapse_rate * tropopause_altitude

    # Calculate speed of sound
    speed_of_sound = sea_level_speed_of_sound * \
        (temperature_at_altitude / sea_level_temperature) ** 0.5
    return speed_of_sound


def velocity_to_mach_with_altitude(velocity_m_s: float, altitude_m: float) -> float:
    """
    Convert velocity from meters per second to Mach number, considering altitude.

    Args:
        velocity_m_s (float): Velocity in meters per second.
        altitude_m (float): Altitude in meters.

    Returns:
        float: Mach number.
    """
    speed_of_sound = speed_of_sound_at_altitude(altitude_m)
    return velocity_m_s / speed_of_sound


############ ACCELERATION ####################


class AccelerationUnit(Enum):
    FEET_PER_SECOND_SQUARED = 'ft/s²'
    STANDARD_GRAVITY = 'g'
    STANDARD_GRAVITY_SWEDEN = 'g_sweden'


def convert_to_meters_per_second_squared(value, unit: AccelerationUnit):
    """
    Convert acceleration from various units to meters per second squared.

    Args:
        value (float): The acceleration value to be converted.
        unit (AccelerationUnit): The unit of the input acceleration.

    Returns:
        float: The acceleration in meters per second squared.
    """
    if unit == AccelerationUnit.FEET_PER_SECOND_SQUARED:
        return value * 0.3048
    elif unit == 'g':
        return value * 9.81
    elif unit == AccelerationUnit.STANDARD_GRAVITY_SWEDEN:
        return value * 9.82
    else:
        raise ValueError(
            "Unsupported unit. Please use a valid AccelerationUnit.")


########### TEMPERATURE ################


class TemperatureUnit(Enum):
    CELSIUS = 'celsius'
    FAHRENHEIT = 'fahrenheit'
    RANKINE = 'rankine'


def convert_to_kelvin(value, unit: TemperatureUnit):
    """
    Convert temperature from various units to Kelvin.

    Args:
        value (float): The temperature value to be converted.
        unit (TemperatureUnit): The unit of the input temperature.

    Returns:
        float: The temperature in Kelvin.
    """
    if unit == TemperatureUnit.CELSIUS:
        return value + 273.15
    elif unit == TemperatureUnit.FAHRENHEIT:
        return (value - 32) * 5/9 + 273.15
    elif unit == TemperatureUnit.RANKINE:
        return value * 5/9
    else:
        raise ValueError(
            "Unsupported unit. Please use a valid TemperatureUnit.")


#########################################################
# #                                                   # #
####         INTERCHANGEABLE THINGS                  ####
# #                                                   # #
#########################################################

############ PRESSURE & TEMPERATURE #####################
def pressure_at_altitude(altitude_m):
    """
    Calculate the approximate atmospheric pressure at a given altitude above sea level.

    Args:
        altitude_m (float): Altitude in meters.

    Returns:
        float: Atmospheric pressure in pascals (Pa).
    """
    # Constants for the International Standard Atmosphere
    sea_level_pressure = 101325  # Pressure at sea level in pascals
    sea_level_temperature = 288.15  # Temperature at sea level in Kelvin
    temperature_lapse_rate = -0.0065  # Temperature lapse rate in K/m
    gas_constant = 8.31447  # Universal gas constant in J/(mol·K)
    molar_mass_of_air = 0.0289644  # Molar mass of Earth's air in kg/mol
    gravity = 9.80665  # Acceleration due to gravity in m/s²

    # Calculate temperature at altitude
    temperature_at_altitude = sea_level_temperature + \
        temperature_lapse_rate * altitude_m

    # Calculate pressure at altitude using the barometric formula
    pressure = sea_level_pressure * (
        (temperature_at_altitude / sea_level_temperature) **
        (gravity * molar_mass_of_air / (gas_constant * temperature_lapse_rate))
    )

    return pressure


def temperature_at_altitude(altitude_m):
    """
    Calculate the approximate temperature at a given altitude above sea level (in the troposphere).

    Args:
        altitude_m (float): Altitude in meters.

    Returns:
        float: Temperature in degrees Celsius.
    """
    # Constants for the International Standard Atmosphere
    # Temperature at sea level in degrees Celsius
    sea_level_temperature_celsius = 15.0
    temperature_lapse_rate = -0.0065     # Temperature lapse rate in °C/m

    # Calculate temperature at altitude
    temperature_at_altitude = sea_level_temperature_celsius + \
        (temperature_lapse_rate * altitude_m)

    return temperature_at_altitude


def gravity_at_altitude(altitude_m):
    """
    Calculate the gravitational acceleration at a given altitude above sea level.

    Args:
        altitude_m (float): Altitude in meters.

    Returns:
        float: Gravitational acceleration in meters per second squared.
    """
    # Constants
    g0 = 9.80665  # Standard gravity at sea level in m/s²
    R = 6371000   # Average radius of the Earth in meters

    # Calculate gravity at altitude
    gravity = g0 * (R / (R + altitude_m))**2

    return gravity
