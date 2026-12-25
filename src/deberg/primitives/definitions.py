""" Filename: definitions.py """

from math import sqrt
from dataclasses import dataclass


@dataclass(slots=True)
class CartesianPoint:
    """ Cartesian Point """
    x: float
    y: float
    z: float

    def __repr__(self):
        """ Custom Representation """
        return f"Point(x={self.x}, y={self.y}, z={self.z})"


@dataclass(slots=True)
class CartesianLineSegment:
    """ Cartesian Line Segment """
    p1: CartesianPoint
    p2: CartesianPoint

    def __repr__(self):
        """ Custom Representation """
        # Delta across each axis
        dx = self.p2.x - self.p1.x
        dy = self.p2.y - self.p1.y
        dz = self.p2.z - self.p1.z

        # Length & unit direction
        length = sqrt(dx **2 + dy **2 + dz **2)

        unit = [0, 0, 0]
        if length > 0:
            # Guard Statement for division by zero errors
            unit = [dx / length, dy / length, dz / length]

        return f"Segment(p={self.p1}, l={length}, u={unit})"
