"""Pre-chorus 2's drones: the one with the eye, the squad on the institute's ledges, the city's, and the two lids that close over the moon."""

from .Private import hero, model, moon, paths

__all__ = ["Hero", "Cloud", "Moon", "city_homes", "city", "squad", "lids", "bank", "gap", "AXIS", "HALF_ANGLE", "drone_mesh"]

Hero, Cloud, Moon, drone_mesh = hero.Hero, model.Cloud, moon.Moon, model.drone_mesh
city_homes, city, squad, lids, bank, gap = paths.city_homes, paths.city, paths.squad, paths.lids, paths.bank, paths.gap
AXIS, HALF_ANGLE = paths.AXIS, paths.HALF_ANGLE
