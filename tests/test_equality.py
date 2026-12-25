"""Tests for SplineGeometry equality comparisons."""

import copy
from unittest.mock import ANY

from geomdl import BSpline, NURBS, multi


def _make_nurbs_curve(ctrlpts=None, weights=None, kv=None, degree=2, **kwargs):
    curve = NURBS.Curve(**kwargs)
    curve.degree = degree
    curve.ctrlpts = ctrlpts if ctrlpts is not None else [[0.0, 0.0], [1.0, 2.0], [3.0, 1.0], [4.0, 0.0]]
    if weights is not None:
        curve.weights = weights
    curve.knotvector = kv if kv is not None else [0.0, 0.0, 0.0, 0.5, 1.0, 1.0, 1.0]
    return curve


def _make_bspline_curve(ctrlpts=None, kv=None, degree=2, **kwargs):
    curve = BSpline.Curve(**kwargs)
    curve.degree = degree
    curve.ctrlpts = ctrlpts if ctrlpts is not None else [[0.0, 0.0], [1.0, 2.0], [3.0, 1.0], [4.0, 0.0]]
    curve.knotvector = kv if kv is not None else [0.0, 0.0, 0.0, 0.5, 1.0, 1.0, 1.0]
    return curve


def _make_nurbs_surface(ctrlptsw=None, kv_u=None, kv_v=None, size_u=2, size_v=2, **kwargs):
    surf = NURBS.Surface(**kwargs)
    surf.degree_u = 1
    surf.degree_v = 1
    pts = (
        ctrlptsw
        if ctrlptsw is not None
        else [
            [0.0, 0.0, 0.0, 1.0],
            [0.0, 1.0, 0.0, 1.0],
            [1.0, 0.0, 0.0, 1.0],
            [1.0, 1.0, 0.0, 1.0],
        ]
    )
    surf.set_ctrlpts(pts, size_u, size_v)
    surf.knotvector_u = kv_u if kv_u is not None else [0.0, 0.0, 1.0, 1.0]
    surf.knotvector_v = kv_v if kv_v is not None else [0.0, 0.0, 1.0, 1.0]
    return surf


def _make_bspline_volume(z_last=1.0, **kwargs):
    vol = BSpline.Volume(**kwargs)
    vol.degree_u = 1
    vol.degree_v = 1
    vol.degree_w = 1
    pts = [[float(x), float(y), float(z)] for z in (0, 1) for y in (0, 1) for x in (0, 1)]
    pts[-1][2] = z_last
    vol.set_ctrlpts(pts, 2, 2, 2)
    vol.knotvector_u = [0.0, 0.0, 1.0, 1.0]
    vol.knotvector_v = [0.0, 0.0, 1.0, 1.0]
    vol.knotvector_w = [0.0, 0.0, 1.0, 1.0]
    return vol


def test_nurbs_curve_equality_small_and_large_ctrlpt_diffs():
    c1 = _make_nurbs_curve()
    c_same = copy.deepcopy(c1)
    c_small_diff = _make_nurbs_curve(ctrlpts=[[0.0, 0.0], [1.0, 2.5], [3.0, 1.0], [4.0, 0.0]])
    c_large_diff = _make_nurbs_curve(ctrlpts=[[0.0, 0.0], [100.0, 200.0], [3.0, 1.0], [4.0, 0.0]])

    assert c1 == c_same
    assert not (c1 != c_same)
    assert c1 != c_small_diff
    assert not (c1 == c_small_diff)
    assert c1 != c_large_diff
    assert not (c1 == c_large_diff)


def test_curve_equality_detects_knotvector_weight_degree_and_dim_differences():
    c1 = _make_nurbs_curve(kv=[0.0, 0.0, 0.0, 0.25, 1.0, 1.0, 1.0])
    c_diff_kv = _make_nurbs_curve(kv=[0.0, 0.0, 0.0, 0.75, 1.0, 1.0, 1.0])
    c_diff_kv_len = copy.deepcopy(c1)
    c_diff_kv_len.insert_knot(0.5)
    c_diff_deg = _make_nurbs_curve(degree=1, kv=[0.0, 0.0, 0.33, 0.66, 1.0, 1.0])
    c_diff_dim = _make_nurbs_curve(ctrlpts=[[0.0, 0.0, 0.0], [1.0, 2.0, 0.0], [3.0, 1.0, 0.0], [4.0, 0.0, 0.0]])
    c_diff_weight = _make_nurbs_curve(
        kv=[0.0, 0.0, 0.0, 0.25, 1.0, 1.0, 1.0],
        weights=[1.0, 2.0, 1.0, 1.0],
    )
    c_origin_weight_a = _make_nurbs_curve(
        ctrlpts=[[0.0, 0.0], [0.0, 0.0], [3.0, 1.0], [4.0, 0.0]],
        weights=[1.0, 1.0, 1.0, 1.0],
    )
    c_origin_weight_b = _make_nurbs_curve(
        ctrlpts=[[0.0, 0.0], [0.0, 0.0], [3.0, 1.0], [4.0, 0.0]],
        weights=[1.0, 3.0, 1.0, 1.0],
    )

    assert c1 != c_diff_kv
    assert c1 != c_diff_kv_len
    assert c1 != c_diff_deg
    assert c1 != c_diff_dim
    assert c1 != c_diff_weight
    assert c_origin_weight_a != c_origin_weight_b

    # Same ctrlpts and degree, one with knotvector unset and one with knotvector set
    c_no_kv = BSpline.Curve()
    c_no_kv.degree = 2
    c_no_kv.ctrlpts = [[0.0, 0.0], [1.0, 2.0], [3.0, 1.0], [4.0, 0.0]]
    assert c_no_kv != _make_bspline_curve()


def test_equality_respects_precision_bounds_clamp_and_symmetry():
    c1 = _make_bspline_curve(precision=6)
    c_within = _make_bspline_curve(
        ctrlpts=[[0.0, 0.0], [1.0, 2.0 + 5e-7], [3.0, 1.0], [4.0, 0.0]],
        precision=6,
    )
    c_outside = _make_bspline_curve(
        ctrlpts=[[0.0, 0.0], [1.0, 2.0 + 2e-6], [3.0, 1.0], [4.0, 0.0]],
        precision=6,
    )
    # Exact inclusive boundary (diff == 10**-2 == 0.01)
    c_p2 = _make_bspline_curve(ctrlpts=[[0.0, 0.0], [0.0, 0.0], [3.0, 1.0], [4.0, 0.0]], precision=2)
    c_p2_boundary = _make_bspline_curve(ctrlpts=[[0.0, 0.0], [0.0, 0.01], [3.0, 1.0], [4.0, 0.0]], precision=2)
    c_p2_over = _make_bspline_curve(ctrlpts=[[0.0, 0.0], [0.0, 0.011], [3.0, 1.0], [4.0, 0.0]], precision=2)

    assert c1 == c_within
    assert c_within == c1
    assert c1 != c_outside
    assert c_outside != c1
    assert c_p2 == c_p2_boundary
    assert c_p2 != c_p2_over

    # precision=0 and negative precision clamp to tol=1.0
    c_p0 = _make_bspline_curve(
        ctrlpts=[[0.0, 0.0], [0.0, 0.0], [3.0, 1.0], [4.0, 0.0]], normalize_kv=False, precision=0
    )
    c_p0_close = _make_bspline_curve(
        ctrlpts=[[0.0, 0.0], [0.0, 0.5], [3.0, 1.0], [4.0, 0.0]], normalize_kv=False, precision=0
    )
    c_p0_far = _make_bspline_curve(
        ctrlpts=[[0.0, 0.0], [0.0, 1.5], [3.0, 1.0], [4.0, 0.0]], normalize_kv=False, precision=0
    )
    assert c_p0 == c_p0_close
    assert c_p0 != c_p0_far

    c_pneg = _make_bspline_curve(
        ctrlpts=[[0.0, 0.0], [0.0, 0.0], [3.0, 1.0], [4.0, 0.0]], normalize_kv=False, precision=-5
    )
    c_pneg_far = _make_bspline_curve(
        ctrlpts=[[0.0, 0.0], [0.0, 2.0], [3.0, 1.0], [4.0, 0.0]], normalize_kv=False, precision=-5
    )
    assert c_pneg == c_p0_close
    assert c_pneg != c_pneg_far

    # Symmetry across different precision settings (coarser precision governs)
    c_coarse = BSpline.Curve(precision=6)
    c_coarse.degree = 1
    c_coarse.ctrlpts = [[0.0, 0.0], [1.0, 1.0], [2.0, 0.0]]
    c_coarse.knotvector = [0.0, 0.0, 1.0, 3.0, 3.0]

    c_fine = BSpline.Curve(precision=18)
    c_fine.degree = 1
    c_fine.ctrlpts = [[0.0, 0.0], [1.0, 1.0], [2.0, 0.0]]
    c_fine.knotvector = [0.0, 0.0, 1.0, 3.0, 3.0]

    assert c_coarse == c_fine
    assert c_fine == c_coarse

    c_fine_diff = BSpline.Curve(precision=18)
    c_fine_diff.degree = 1
    c_fine_diff.ctrlpts = [[0.0, 0.0], [1.0, 1.0 + 1e-4], [2.0, 0.0]]
    c_fine_diff.knotvector = [0.0, 0.0, 1.0, 3.0, 3.0]

    assert c_coarse != c_fine_diff
    assert c_fine_diff != c_coarse


def test_surface_and_volume_equality():
    s1 = _make_nurbs_surface()
    s_same = copy.deepcopy(s1)
    s_diff = _make_nurbs_surface(
        ctrlptsw=[
            [0.0, 0.0, 0.0, 1.0],
            [0.0, 1.0, 0.0, 1.0],
            [1.0, 0.0, 0.0, 1.0],
            [1.0, 1.0, 0.5, 1.0],
        ]
    )
    assert s1 == s_same
    assert s1 != s_diff

    # Unpopulated surface with matching ctrlpts_size_u/v must not equal populated one
    s_empty = BSpline.Surface()
    s_empty.degree_u = 1
    s_empty.degree_v = 1
    s_empty.ctrlpts_size_u = 2
    s_empty.ctrlpts_size_v = 2
    s_pop = BSpline.Surface()
    s_pop.degree_u = 1
    s_pop.degree_v = 1
    s_pop.set_ctrlpts([[0.0, 0.0, 0.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [1.0, 1.0, 0.0]], 2, 2)
    assert s_empty != s_pop
    assert s_pop != s_empty

    # Surfaces with same total control point count but transposed grid (2x3 vs 3x2) differ
    pts6 = [[float(i), float(j), 0.0] for i in range(2) for j in range(3)]
    s_2x3 = BSpline.Surface()
    s_2x3.degree_u = 1
    s_2x3.degree_v = 1
    s_2x3.set_ctrlpts(pts6, 2, 3)
    s_3x2 = BSpline.Surface()
    s_3x2.degree_u = 1
    s_3x2.degree_v = 1
    s_3x2.set_ctrlpts(pts6, 3, 2)
    assert s_2x3 != s_3x2

    v1 = _make_bspline_volume(z_last=1.0)
    v_same = _make_bspline_volume(z_last=1.0)
    v_diff = _make_bspline_volume(z_last=1.5)
    assert v1 == v_same
    assert v1 != v_diff


def test_empty_tuple_inf_nan_metadata_and_non_spline_comparisons():
    # Two empty geometries of the same kind compare equal
    assert BSpline.Curve() == BSpline.Curve()
    assert NURBS.Curve() == NURBS.Curve()
    assert BSpline.Surface() == BSpline.Surface()
    assert BSpline.Curve() != NURBS.Curve()
    assert BSpline.Curve() != BSpline.Surface()

    b_curve = _make_bspline_curve()
    n_curve = _make_nurbs_curve()
    assert b_curve != n_curve

    # Tuple vs list unnormalized knot vectors compare equal
    c_list = _make_bspline_curve(kv=[0.0, 0.0, 0.0, 0.5, 1.0, 1.0, 1.0], normalize_kv=False)
    c_tuple = _make_bspline_curve(kv=(0.0, 0.0, 0.0, 0.5, 1.0, 1.0, 1.0), normalize_kv=False)
    assert c_list == c_tuple
    assert c_tuple == c_list

    # Metadata/evaluation differences do not break geometric equality
    b_meta = copy.deepcopy(b_curve)
    b_meta.name = "other"
    b_meta.id = 99
    b_meta.delta = 0.05
    b_meta.evaluate()
    assert b_curve == b_meta

    # Extreme precision where 10**-precision underflows to 0.0 stays reflexive
    c_exact = _make_bspline_curve(precision=500)
    assert c_exact == copy.deepcopy(c_exact)

    # Inf and NaN semantics follow math.isclose / IEEE-754
    c_pos_inf = _make_bspline_curve(ctrlpts=[[0.0, 0.0], [float("inf"), 2.0], [3.0, 1.0], [4.0, 0.0]])
    c_neg_inf = _make_bspline_curve(ctrlpts=[[0.0, 0.0], [float("-inf"), 2.0], [3.0, 1.0], [4.0, 0.0]])
    assert c_pos_inf == copy.deepcopy(c_pos_inf)
    assert c_pos_inf != c_neg_inf

    c_nan = _make_bspline_curve(ctrlpts=[[0.0, 0.0], [float("nan"), 2.0], [3.0, 1.0], [4.0, 0.0]])
    assert not (c_nan == c_nan)
    assert c_nan != c_nan

    # Non-spline comparisons delegate via NotImplemented
    assert b_curve != None  # noqa: E711
    assert b_curve != "not a curve"
    assert b_curve != multi.CurveContainer(b_curve)
    assert b_curve == ANY
    assert not (b_curve != ANY)
