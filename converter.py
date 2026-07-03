"""
converter.py
Core temperature conversion logic for ThermoSwift Pro.
Supports Celsius, Fahrenheit, and Kelvin conversions.
"""

VALID_UNITS = ("Celsius", "Fahrenheit", "Kelvin")

UNIT_SYMBOLS = {
    "Celsius": "°C",
    "Fahrenheit": "°F",
    "Kelvin": "K",
}


class ConversionError(Exception):
    """Raised when a conversion cannot be performed."""
    pass


def _to_celsius(value: float, unit: str) -> float:
    """Normalize any supported unit to Celsius as an intermediate step."""
    if unit == "Celsius":
        return value
    if unit == "Fahrenheit":
        return (value - 32) * 5 / 9
    if unit == "Kelvin":
        return value - 273.15
    raise ConversionError(f"Unsupported unit: {unit}")


def _from_celsius(celsius: float, unit: str) -> float:
    """Convert a Celsius value into the requested target unit."""
    if unit == "Celsius":
        return celsius
    if unit == "Fahrenheit":
        return (celsius * 9 / 5) + 32
    if unit == "Kelvin":
        return celsius + 273.15
    raise ConversionError(f"Unsupported unit: {unit}")


def convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    """
    Convert `value` from `from_unit` to `to_unit`.

    Raises:
        ConversionError: if units are invalid or value violates physical limits
        (e.g. below absolute zero).
    """
    if from_unit not in VALID_UNITS or to_unit not in VALID_UNITS:
        raise ConversionError("Invalid temperature unit selected.")

    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ConversionError("Please enter a valid numeric temperature.")

    celsius = _to_celsius(value, from_unit)

    # Absolute zero check (-273.15C). Allow a tiny floating point tolerance.
    if celsius < -273.15 - 1e-6:
        raise ConversionError("Temperature cannot be below absolute zero (-273.15°C).")

    result = _from_celsius(celsius, to_unit)
    return result


def get_temperature_status(value: float, unit: str):
    """
    Return a (emoji, label, color_hex) tuple describing the temperature band.
    The classification is always performed in Celsius equivalence.
    """
    celsius = _to_celsius(value, unit)

    if celsius < 0:
        return ("❄", "Cold", "#2979FF")
    elif 0 <= celsius <= 30:
        return ("😊", "Normal", "#00C853")
    elif 30 < celsius <= 40:
        return ("🔥", "Warm", "#FF7A00")
    else:
        return ("☀", "Hot", "#FF3D00")


def format_result(value: float, precision: int = 2) -> str:
    """Format a numeric result to the given decimal precision."""
    try:
        return f"{value:.{precision}f}"
    except Exception:
        return str(value)
