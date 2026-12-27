# pylint: skip-file
""" Filename: test_definitions.py """

import unittest
from math import pi, atan2

from deberg.primitives.definitions import (
    CartesianPoint,
    CartesianLineSegment,
    SpatialRelation,
    SpatialSign
)

class TestCartesianPoint(unittest.TestCase):
    """Tests for CartesianPoint."""

    def test_creation(self):
        p = CartesianPoint(1.0, 2.0)
        self.assertEqual(p.x, 1.0)
        self.assertEqual(p.y, 2.0)

    def test_repr(self):
        p = CartesianPoint(1.5, -2.5)
        self.assertEqual(repr(p), "Point(x=1.5, y=-2.5)")

    def test_equality(self):
        self.assertEqual(CartesianPoint(1, 2), CartesianPoint(1, 2))
        self.assertNotEqual(CartesianPoint(1, 2), CartesianPoint(2, 1))

    def test_frozen(self):
        p = CartesianPoint(1, 2)
        with self.assertRaises(AttributeError):
            p.x = 3


class TestCartesianLineSegment(unittest.TestCase):
    """Tests for CartesianLineSegment."""

    def test_creation(self):
        p1 = CartesianPoint(0, 0)
        p2 = CartesianPoint(3, 4)
        seg = CartesianLineSegment(p1, p2)
        self.assertEqual(seg.p1, p1)
        self.assertEqual(seg.p2, p2)

    def test_distinct_endpoints_required(self):
        p = CartesianPoint(1, 1)
        with self.assertRaises(ValueError) as ctx:
            CartesianLineSegment(p, p)
        self.assertIn("distinct endpoints", str(ctx.exception))

    def test_repr(self):
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(3, 4))
        r = repr(seg)
        self.assertIn("Segment(p=Point(x=0, y=0)", r)
        self.assertIn("l=5.0", r)
        self.assertIn("u=(0.6, 0.8)", r)

    def test_repr_horizontal(self):
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(2, 0))
        r = repr(seg)
        self.assertIn("l=2.0", r)
        self.assertIn("u=(1.0, 0.0)", r)

    def test_frozen(self):
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 0))
        with self.assertRaises(AttributeError):
            seg.p1 = CartesianPoint(2, 2)


class TestSpatialSign(unittest.TestCase):
    """Tests for SpatialSign."""

    def setUp(self):
        # Segment along positive x-axis from (0,0) to (1,0)
        self.seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 0))

    def test_point_left_of_segment(self):
        # Point above the x-axis -> determinant positive -> +1
        p = CartesianPoint(0.5, 1.0)
        self.assertEqual(SpatialSign(p, self.seg).value, 1)

    def test_point_right_of_segment(self):
        # Point below the x-axis -> determinant negative -> -1
        p = CartesianPoint(0.5, -1.0)
        self.assertEqual(SpatialSign(p, self.seg).value, -1)

    def test_point_on_segment_line(self):
        p = CartesianPoint(2.0, 0.0)
        self.assertEqual(SpatialSign(p, self.seg).value, 0)

    def test_point_at_endpoint(self):
        p = CartesianPoint(0, 0)
        self.assertEqual(SpatialSign(p, self.seg).value, 0)

    def test_tolerance_boundary(self):
        # With sigma=1e-9 and length 1, scale=1e-9.
        # A determinant of exactly 1e-9 should yield 0 (not > scale).
        p = CartesianPoint(0.5, 1e-9)
        self.assertEqual(SpatialSign(p, self.seg).value, 0)

    def test_tolerance_just_above(self):
        p = CartesianPoint(0.5, 2e-9)
        self.assertEqual(SpatialSign(p, self.seg).value, 1)

    def test_tolerance_just_below(self):
        p = CartesianPoint(0.5, -2e-9)
        self.assertEqual(SpatialSign(p, self.seg).value, -1)

    def test_custom_sigma(self):
        # Large sigma should classify nearby points as 0
        p = CartesianPoint(0.5, 0.01)
        self.assertEqual(SpatialSign(p, self.seg, sigma=0.1).value, 0)
        self.assertEqual(SpatialSign(p, self.seg, sigma=1e-9).value, 1)

    def test_diagonal_segment(self):
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 1))
        # Point (0,1) is left of diagonal (0,0)->(1,1): determinant = 1*1 - 1*0 = 1 > 0
        self.assertEqual(SpatialSign(CartesianPoint(0, 1), seg).value, 1)
        # Point (1,0) is right: determinant = 1*0 - 1*1 = -1 < 0
        self.assertEqual(SpatialSign(CartesianPoint(1, 0), seg).value, -1)

    def test_repr(self):
        p = CartesianPoint(0.5, 1.0)
        s = SpatialSign(p, self.seg)
        self.assertEqual(repr(s), "SignedRelation(1)")

    def test_frozen(self):
        s = SpatialSign(CartesianPoint(0.5, 1.0), self.seg)
        with self.assertRaises(AttributeError):
            s.value = 0


class TestSpatialRelation(unittest.TestCase):
    """Tests for SpatialRelation."""

    def setUp(self):
        self.seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 0))

    def test_point_along_positive_axis(self):
        # (1,0) from (0,0) along +x -> angle 0
        r = SpatialRelation(CartesianPoint(2.0, 0.0), self.seg).value
        self.assertAlmostEqual(r, 0.0)

    def test_point_above_segment(self):
        # (0,1) relative to (0,0) with AB=(1,0): det=1, dot=0 -> atan2(1,0)=pi/2
        r = SpatialRelation(CartesianPoint(0.0, 1.0), self.seg).value
        self.assertAlmostEqual(r, pi / 2)

    def test_point_below_segment(self):
        # (0,-1): det=-1, dot=0 -> atan2(-1,0)=-pi/2
        r = SpatialRelation(CartesianPoint(0.0, -1.0), self.seg).value
        self.assertAlmostEqual(r, -pi / 2)

    def test_point_behind_segment(self):
        # (-1,0): det=0, dot=-1 -> atan2(0,-1)=pi
        r = SpatialRelation(CartesianPoint(-1.0, 0.0), self.seg).value
        self.assertAlmostEqual(r, pi)

    def test_point_at_endpoint(self):
        # (0,0): AP=(0,0) -> det=0, dot=0 -> atan2(0,0)=0
        r = SpatialRelation(CartesianPoint(0.0, 0.0), self.seg).value
        self.assertAlmostEqual(r, 0.0)

    def test_diagonal_segment(self):
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 1))
        # Point (0,1) relative to (0,0): AB=(1,1), AP=(0,1)
        # det = 1*1 - 1*0 = 1, dot = 1*0 + 1*1 = 1 -> atan2(1,1)=pi/4
        r = SpatialRelation(CartesianPoint(0, 1), seg).value
        self.assertAlmostEqual(r, pi / 4)

    def test_angle_matches_atan2_formula(self):
        seg = CartesianLineSegment(CartesianPoint(1, 2), CartesianPoint(4, 6))
        p = CartesianPoint(2, 5)
        ab_x, ab_y = 3, 4
        ap_x, ap_y = 1, 3
        expected = atan2(ab_x * ap_y - ab_y * ap_x, ab_x * ap_x + ab_y * ap_y)
        r = SpatialRelation(p, seg).value
        self.assertAlmostEqual(r, expected)

    def test_range_within_minus_pi_to_pi(self):
        seg = CartesianLineSegment(CartesianPoint(0, 0), CartesianPoint(1, 0))
        for x in (-2, -1, 0, 1, 2):
            for y in (-2, -1, 0, 1, 2):
                r = SpatialRelation(CartesianPoint(x, y), seg).value
                self.assertGreater(r, -pi)
                self.assertLessEqual(r, pi)

    def test_repr(self):
        s = SpatialRelation(CartesianPoint(0.0, 1.0), self.seg)
        self.assertTrue(repr(s).startswith("Relation("))

    def test_frozen(self):
        s = SpatialRelation(CartesianPoint(0.0, 1.0), self.seg)
        with self.assertRaises(AttributeError):
            s.value = 0.0


if __name__ == "__main__":
    unittest.main()