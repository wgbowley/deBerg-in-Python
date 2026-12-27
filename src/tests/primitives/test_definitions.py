# pylint: skip-file
""" Filename: test_definitions.py """

import unittest
from math import pi, atan2

from deberg.primitives.definitions import CartesianPoint, CartesianLineSegment
from deberg.primitives.definitions import SpatialRelation, SpatialSign


class TestCartesianPoint(unittest.TestCase):
    """Tests for CartesianPoint."""
    def test_creation(self):
        """ Creation of a point. """
        p = CartesianPoint(1.0, 2.0)
        self.assertEqual(p.x, 1.0)
        self.assertEqual(p.y, 2.0)

    def test_repr(self):
        """ Creation of a point for representation test"""
        p = CartesianPoint(1.5, -2.5)
        self.assertEqual(repr(p), "Point(x=1.5, y=-2.5)")

    def test_equality(self):
        """ Test equality of different and equal points. """
        self.assertEqual(CartesianPoint(1, 2), CartesianPoint(1, 2))
        self.assertNotEqual(CartesianPoint(1, 2), CartesianPoint(2, 1))

    def test_frozen(self):
        """ Check if the point is frozen. """
        p = CartesianPoint(1, 2)
        with self.assertRaises(AttributeError):
            p.x = 3


class TestCartesianLineSegment(unittest.TestCase):
    """Tests for CartesianLineSegment."""
    def test_creation(self):
        """ Creation of a cartesian line segment. """
        p1 = CartesianPoint(0, 0)
        p2 = CartesianPoint(3, 4)

        seg = CartesianLineSegment(p1, p2)
        self.assertEqual(seg.p1, p1)
        self.assertEqual(seg.p2, p2)

    def test_distinct_endpoints_required(self):
        """ Test distinct point logic. """
        p = CartesianPoint(1, 1)

        with self.assertRaises(ValueError) as ctx:
            CartesianLineSegment(p, p)

        self.assertIn("distinct endpoints", str(ctx.exception))

    def test_repr(self):
        """ Test human representation of a segment, point, length, unit. """
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(3, 4))
        r = repr(seg)

        self.assertIn("Segment(p=Point(x=0, y=0)", r)
        self.assertIn("l=5.0", r)
        self.assertIn("u=(0.6, 0.8)", r)

    def test_repr_horizontal(self):
        """ Tests human representation of a horizontal line segment. """
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(2, 0))
        r = repr(seg)
        self.assertIn("l=2.0", r)
        self.assertIn("u=(1.0, 0.0)", r)

    def test_frozen(self):
        """ Check if the segment is frozen. """
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 0))
        with self.assertRaises(AttributeError):
            seg.p1 = CartesianPoint(2, 2)


class TestSpatialSign(unittest.TestCase):
    """ Tests for SpatialSign. """
    def setUp(self):
        """ Setups a line segment for usage. """
        self.seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 0))

    def test_point_left_of_segment(self):
        """ Test if a point 'left' of the segment is positive. """
        p = CartesianPoint(0.5, 1.0)
        self.assertEqual(SpatialSign(p, self.seg).value, 1)

    def test_point_right_of_segment(self):
        """ Tests if a point 'right' of the segment is negative """
        p = CartesianPoint(0.5, -1.0)
        self.assertEqual(SpatialSign(p, self.seg).value, -1)

    def test_point_on_segment_line(self):
        """ Test a point on the segment line for a determinant of zero"""
        p = CartesianPoint(2.0, 0.0)
        self.assertEqual(SpatialSign(p, self.seg).value, 0)

    def test_point_at_endpoint(self):
        """ Test a point at the endpoint of a segment."""
        p = CartesianPoint(0, 0)
        self.assertEqual(SpatialSign(p, self.seg).value, 0)

    def test_tolerance_boundary(self):
        """ Test sigma of 1e-9 with length 1 for 1e-9 yielding 0. """
        p = CartesianPoint(0.5, 1e-9)
        self.assertEqual(SpatialSign(p, self.seg).value, 0)

    def test_tolerance_just_above(self):
        """ Test sigma of 2e-9 with length 1 for 2e-9 yielding 1. """
        p = CartesianPoint(0.5, 2e-9)
        self.assertEqual(SpatialSign(p, self.seg).value, 1)

    def test_tolerance_just_below(self):
        """ Test sigma of -2e-9 with length 1 for -2e-9 yielding -1. """
        p = CartesianPoint(0.5, -2e-9)
        self.assertEqual(SpatialSign(p, self.seg).value, -1)

    def test_custom_sigma(self):
        """ Tests a large sigma for classifying nearby points as 0. """
        p = CartesianPoint(0.5, 0.01)
        self.assertEqual(SpatialSign(p, self.seg, sigma=0.1).value, 0)
        self.assertEqual(SpatialSign(p, self.seg, sigma=1e-9).value, 1)

    def test_diagonal_segment(self):
        """ Test diagonal segments for 'left' & 'right' determinants. """
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 1))

        self.assertEqual(SpatialSign(CartesianPoint(0, 1), seg).value, 1)
        self.assertEqual(SpatialSign(CartesianPoint(1, 0), seg).value, -1)

    def test_repr(self):
        """ Tests the representation of a spital sign. """
        p = CartesianPoint(0.5, 1.0)
        s = SpatialSign(p, self.seg)
        self.assertEqual(repr(s), "Sign(1)")

    def test_frozen(self):
        """ Check if the sign is frozen. """
        s = SpatialSign(CartesianPoint(0.5, 1.0), self.seg)
        with self.assertRaises(AttributeError):
            s.value = 0


class TestSpatialRelation(unittest.TestCase):
    """Tests for SpatialRelation."""
    def setUp(self):
        """ Setups a line segment for usage. """
        self.seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 0))

    def test_point_along_positive_axis(self):
        """ Tests a line segment on the positive axis against a point on axis. """
        r = SpatialRelation(CartesianPoint(2.0, 0.0), self.seg).value
        self.assertAlmostEqual(r, 0.0)

    def test_point_above_segment(self):
        """ Tests a line segment above a point for a angle of pi/2 -> 90 degrees """
        r = SpatialRelation(CartesianPoint(0.0, 1.0), self.seg).value
        self.assertAlmostEqual(r, pi / 2)

    def test_point_below_segment(self):
        """ Tests a point below the segment for a -pi/2 -> -90 degree angle. """
        r = SpatialRelation(CartesianPoint(0.0, -1.0), self.seg).value
        self.assertAlmostEqual(r, -pi / 2)

    def test_point_behind_segment(self):
        """ Tests a point behind a segment on x-axis -> 180 degree angle. """
        r = SpatialRelation(CartesianPoint(-1.0, 0.0), self.seg).value
        self.assertAlmostEqual(r, pi)

    def test_point_at_endpoint(self):
        """ Tests a point on the segment -> value error (zero AP vector). """
        with self.assertRaises(ValueError):
            SpatialRelation(CartesianPoint(0.0, 0.0), self.seg).value

    def test_diagonal_segment(self):
        """ Tests a point diagonal to segment -> 45 degree angle. """
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 1))
        r = SpatialRelation(CartesianPoint(0, 1), seg).value
        self.assertAlmostEqual(r, pi / 4)

    def test_repr(self):
        """ Tests the representation of a spital relation. """
        s = SpatialRelation(CartesianPoint(0.0, 1.0), self.seg)
        self.assertTrue(repr(s).startswith("Relation("))

    def test_frozen(self):
        """ Check if the relation is frozen. """
        s = SpatialRelation(CartesianPoint(0.0, 1.0), self.seg)
        with self.assertRaises(AttributeError):
            s.value = 0.0


if __name__ == "__main__":
    unittest.main()