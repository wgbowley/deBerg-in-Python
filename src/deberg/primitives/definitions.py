""" Filename: definitions.py """

from math import hypot, atan2
from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class CartesianPoint:
    """ Cartesian Point """
    x: float
    y: float

    def __repr__(self) -> str:
        """ Custom Representation """
        return f"Point(x={self.x}, y={self.y})"


@dataclass(slots=True, frozen=True)
class CartesianLineSegment:
    """ Cartesian Line Segment """
    p1: CartesianPoint
    p2: CartesianPoint

    def __repr__(self) -> str:
        """ Custom Representation """
        # Delta across each axis
        dx = self.p2.x - self.p1.x
        dy = self.p2.y - self.p1.y

        # Length & unit direction
        length = hypot(dx, dy)

        unit = None
        if length > 0:
            # Guard Statement for division by zero errors
            unit = (dx / length, dy / length)

        return f"Segment(p={self.p1}, l={length}, u={unit})"


@dataclass(slots=True, frozen=True, init=False)
class SignedSpatialRelation:
    """ Signed Spatial relation between a line segment and a point (-1, 0, 1) """
    value: int

    def __init__(self, p: CartesianPoint, ab: CartesianLineSegment) -> None:
        """ Constructs the signed relation via the determinant """
        term1 = (ab.p2.x - ab.p1.x) * (p.y - ab.p1.y)
        term2 = (ab.p2.y - ab.p1.y) * (p.x - ab.p1.x)
        determinant = term1 - term2

        # NOTE: Numerical Precision (sigma) for a task should be added for numerical noise.
        relation =  (determinant > 0) - (determinant < 0)
        object.__setattr__(self, "value", relation)

    def __repr__(self) -> str:
        """ Custom Representation """
        return f"SignedRelation({self.value})"


@dataclass(slots=True, frozen=True, init=False)
class SpatialRelation:
    """ Spatial Relation between a line segment and a point (-pi, pi] """
    value: float

    def __init__(self, p: CartesianPoint, ab: CartesianLineSegment) -> None:
        """ Constructs the dataclass value via using the determinant & dot product """
        term1 = (ab.p2.x - ab.p1.x) * (p.y - ab.p1.y)
        term2 = (ab.p2.y - ab.p1.y) * (p.x - ab.p1.x)
        determinant = term1 - term2

        # Computes the dot product between AB & AP
        term1 = (ab.p2.x - ab.p1.x) * (p.x - ab.p1.x)
        term2 = (ab.p2.y - ab.p1.y) * (p.y - ab.p1.y)
        dot = term1 + term2

        # Computes the angle between AB & AP using arc-tan (-pi, pi]
        angle = atan2(determinant, dot)
        object.__setattr__(self, "value", angle)

    def __repr__(self) -> str:
        """ Custom Representation """
        return f"Relation({self.value})"
