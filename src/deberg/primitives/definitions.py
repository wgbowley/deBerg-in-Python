""" Filename: definitions.py """

from math import hypot, atan2, pi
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

    def __post_init__(self) -> None:
        """ Ensure the segment has non-zero length """
        if self.p1 == self.p2:
            msg = f"CartesianLineSegment requires distinct endpoints, got {self.p1} for both"
            raise ValueError(msg)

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
class SpatialSign:
    """ Spatial sign between a line segment and a point (-1, 0, 1) """
    value: int

    def __init__(self, p: CartesianPoint, ab: CartesianLineSegment, sigma: float = 1e-9) -> None:
        """ Constructs the spatial sign via the determinant """
        ab_x, ab_y = ab.p2.x - ab.p1.x, ab.p2.y - ab.p1.y

        # Computes the determinant via AB & AP
        term1 = (ab_x) * (p.y - ab.p1.y)
        term2 = (ab_y) * (p.x - ab.p1.x)
        determinant = term1 - term2

        # Scales the sigma term via segment length & determines the sign.
        scale = hypot(ab_x, ab_y) * sigma

        relation = 0
        if determinant > scale: relation = 1
        if determinant < -scale: relation = -1

        object.__setattr__(self, "value", relation)

    def __repr__(self) -> str:
        """ Custom Representation """
        return f"Sign({self.value})"


@dataclass(slots=True, frozen=True, init=False)
class SpatialRelation:
    """ Spatial relation between a line segment and a point (-pi, pi] """
    value: float

    def __init__(self, p: CartesianPoint, ab: CartesianLineSegment) -> None:
        """ Constructs the dataclass value via using the determinant & dot product """
        ab_x, ab_y = ab.p2.x - ab.p1.x, ab.p2.y - ab.p1.y
        ap_x, ap_y = p.x - ab.p1.x, p.y - ab.p1.y

        if ap_x == 0 and ap_y == 0:
            # Requires a vector to measure against.
            msg = "SpatialRelation requires a non-zero AP vector"
            raise ValueError(msg)

        # Computes the determinant & dot product between AB & AP
        determinant = ab_x * ap_y - ab_y * ap_x
        dot = ab_x * ap_x + ab_y * ap_y

        # Computes the angle between AB & AP using arc-tan (-pi, pi]
        angle = atan2(determinant, dot)
        if angle == -pi: angle = pi

        object.__setattr__(self, "value", angle)

    def __repr__(self) -> str:
        """ Custom Representation """
        return f"Relation({self.value})"
