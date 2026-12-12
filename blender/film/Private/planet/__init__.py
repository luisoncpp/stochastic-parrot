"""H2's Earth at night: real coasts and cities, and D2's wings as the dark that covers it. Public interface: Earth, spot (longitude and latitude to the world), RADIUS."""

from .Private import globe

__all__ = ["Earth", "spot", "RADIUS", "FACING"]

Earth, spot, RADIUS, FACING = globe.Earth, globe.spot, globe.RADIUS, globe.FACING
