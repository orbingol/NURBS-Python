"""Tests for the NURBS-Python package.

Requires "pytest" to run.
"""

from pytest import fixture, mark, raises
from geomdl import BSpline
from geomdl import NURBS
from geomdl import evaluators
from geomdl import convert
from geomdl import helpers
from geomdl import operations
from geomdl.exceptions import GeomdlException

GEOMDL_DELTA = 0.001


@fixture
def spline_surf():
    """Creates a B-spline surface instance"""
    # Create a surface instance
    surf = BSpline.Surface()

    # Set degrees
    surf.degree_u = 3
    surf.degree_v = 3

    ctrlpts = [
        [-25.0, -25.0, -10.0],
        [-25.0, -15.0, -5.0],
        [-25.0, -5.0, 0.0],
        [-25.0, 5.0, 0.0],
        [-25.0, 15.0, -5.0],
        [-25.0, 25.0, -10.0],
        [-15.0, -25.0, -8.0],
        [-15.0, -15.0, -4.0],
        [-15.0, -5.0, -4.0],
        [-15.0, 5.0, -4.0],
        [-15.0, 15.0, -4.0],
        [-15.0, 25.0, -8.0],
        [-5.0, -25.0, -5.0],
        [-5.0, -15.0, -3.0],
        [-5.0, -5.0, -8.0],
        [-5.0, 5.0, -8.0],
        [-5.0, 15.0, -3.0],
        [-5.0, 25.0, -5.0],
        [5.0, -25.0, -3.0],
        [5.0, -15.0, -2.0],
        [5.0, -5.0, -8.0],
        [5.0, 5.0, -8.0],
        [5.0, 15.0, -2.0],
        [5.0, 25.0, -3.0],
        [15.0, -25.0, -8.0],
        [15.0, -15.0, -4.0],
        [15.0, -5.0, -4.0],
        [15.0, 5.0, -4.0],
        [15.0, 15.0, -4.0],
        [15.0, 25.0, -8.0],
        [25.0, -25.0, -10.0],
        [25.0, -15.0, -5.0],
        [25.0, -5.0, 2.0],
        [25.0, 5.0, 2.0],
        [25.0, 15.0, -5.0],
        [25.0, 25.0, -10.0],
    ]

    # Set control points
    surf.set_ctrlpts(ctrlpts, 6, 6)

    # Set knot vectors
    surf.knotvector_u = [0.0, 0.0, 0.0, 0.0, 0.33, 0.66, 1.0, 1.0, 1.0, 1.0]
    surf.knotvector_v = [0.0, 0.0, 0.0, 0.0, 0.33, 0.66, 1.0, 1.0, 1.0, 1.0]

    return surf


def test_bspline_curve_name(spline_surf):
    spline_surf.name = "Surface Testing"
    assert spline_surf.name == "Surface Testing"


def test_bspline_surface_degree_u(spline_surf):
    assert spline_surf.degree_u == 3


def test_bspline_surface_degree_v(spline_surf):
    assert spline_surf.degree_v == 3


def test_bspline_surface_ctrlpts(spline_surf):
    assert spline_surf.ctrlpts2d[1][1] == [-15.0, -15.0, -4.0]
    assert spline_surf.dimension == 3


def test_bspline_surface_knot_vector_u(spline_surf):
    assert spline_surf.knotvector_u == [0.0, 0.0, 0.0, 0.0, 0.33, 0.66, 1.0, 1.0, 1.0, 1.0]


def test_bspline_surface_knot_vector_v(spline_surf):
    assert spline_surf.knotvector_v == [0.0, 0.0, 0.0, 0.0, 0.33, 0.66, 1.0, 1.0, 1.0, 1.0]


@mark.parametrize(
    "param, res",
    [
        ((0.0, 0.0), (-25.0, -25.0, -10.0)),
        ((0.0, 0.2), (-25.0, -11.403, -3.385)),
        ((0.0, 1.0), (-25.0, 25.0, -10.0)),
        ((0.3, 0.0), (-7.006, -25.0, -5.725)),
        ((0.3, 0.4), [-7.006, -3.308, -6.265]),
        ((0.3, 1.0), [-7.006, 25.0, -5.725]),
        ((0.6, 0.0), (3.533, -25.0, -4.224)),
        ((0.6, 0.6), (3.533, 3.533, -6.801)),
        ((0.6, 1.0), (3.533, 25.0, -4.224)),
        ((1.0, 0.0), (25.0, -25.0, -10.0)),
        ((1.0, 0.8), (25.0, 11.636, -2.751)),
        ((1.0, 1.0), (25.0, 25.0, -10.0)),
    ],
)
def test_bspline_surface_eval(spline_surf, param, res):
    evalpt = spline_surf.evaluate_single(param)
    assert abs(evalpt[0] - res[0]) < GEOMDL_DELTA
    assert abs(evalpt[1] - res[1]) < GEOMDL_DELTA
    assert abs(evalpt[2] - res[2]) < GEOMDL_DELTA


def test_bspline_surface_deriv(spline_surf):
    der1 = spline_surf.derivatives(u=0.35, v=0.35, order=2)
    spline_surf.evaluator = evaluators.SurfaceEvaluator2()
    der2 = spline_surf.derivatives(u=0.35, v=0.35, order=2)
    for ki in range(0, 3):
        for li in range(0, 3 - ki):
            assert abs(der1[ki][li][0] - der2[ki][li][0]) < GEOMDL_DELTA
            assert abs(der1[ki][li][1] - der2[ki][li][1]) < GEOMDL_DELTA
            assert abs(der1[ki][li][2] - der2[ki][li][2]) < GEOMDL_DELTA


@mark.parametrize(
    "params, uv, res",
    [
        (dict(u=0.3, v=0.4), (0.3, 0.4), (-7.006, -3.308, -6.265)),
        (dict(u=0.3, num_u=2), (0.3, 0.4), (-7.006, -3.308, -6.265)),
        (dict(v=0.3, num_v=2), (0.3, 0.4), (-7.006, -3.308, -6.265)),
    ],
)
def test_bspline_surface_insert_knot_eval(spline_surf, params, uv, res):
    # Insert knot
    spline_surf.insert_knot(**params)

    # Evaluate surface
    evalpt = spline_surf.evaluate_single(uv)

    assert abs(evalpt[0] - res[0]) < GEOMDL_DELTA
    assert abs(evalpt[1] - res[1]) < GEOMDL_DELTA
    assert abs(evalpt[2] - res[2]) < GEOMDL_DELTA


@mark.parametrize("params, idx, val", [(dict(v=0.3, num_v=2), 4, 0.3), (dict(v=0.3, num_v=2), 6, 0.33)])
def test_bspline_surface_insert_knot_kv_v(spline_surf, params, idx, val):
    # Insert knot
    spline_surf.insert_knot(**params)

    assert spline_surf.knotvector_v[idx] == val


@mark.parametrize("params, idx, val", [(dict(u=0.33, num_u=2), 3, 0.0), (dict(u=0.33, num_u=1), 6, 0.66)])
def test_bspline_surface_insert_kv_u(spline_surf, params, idx, val):
    # Insert knot
    spline_surf.insert_knot(**params)

    assert spline_surf.knotvector_u[idx] == val


@mark.parametrize("param, num_remove", [(0.33, 1), (0.66, 1)])
def test_bspline_surface_remove_knot_u(spline_surf, param, num_remove):
    s_pre = helpers.find_multiplicity(param, spline_surf.knotvector_u)
    c_pre = spline_surf.ctrlpts_size_u
    spline_surf.remove_knot(u=param, num_u=num_remove)
    s_post = helpers.find_multiplicity(param, spline_surf.knotvector_u)
    c_post = spline_surf.ctrlpts_size_u

    assert c_pre - num_remove == c_post
    assert s_pre - num_remove == s_post


@mark.parametrize("param, num_remove", [(0.33, 1), (0.66, 1)])
def test_bspline_surface_remove_knot_v(spline_surf, param, num_remove):
    s_pre = helpers.find_multiplicity(param, spline_surf.knotvector_v)
    c_pre = spline_surf.ctrlpts_size_v
    spline_surf.remove_knot(v=param, num_v=num_remove)
    s_post = helpers.find_multiplicity(param, spline_surf.knotvector_v)
    c_post = spline_surf.ctrlpts_size_v

    assert c_pre - num_remove == c_post
    assert s_pre - num_remove == s_post


def test_bspline_surface_remove_knot_kv_u(spline_surf):
    spline_surf.remove_knot(u=0.66, num_u=1)
    s = helpers.find_multiplicity(0.66, spline_surf.knotvector_u)

    assert 0.66 not in spline_surf.knotvector_u
    assert s == 0


def test_bspline_surface_remove_knot_kv_v(spline_surf):
    spline_surf.remove_knot(v=0.33, num_v=1)
    s = helpers.find_multiplicity(0.33, spline_surf.knotvector_v)

    assert 0.33 not in spline_surf.knotvector_v
    assert s == 0


@fixture
def nurbs_surf(spline_surf):
    surf = convert.bspline_to_nurbs(spline_surf)
    return surf


def test_nurbs_weights(nurbs_surf):
    assert len(nurbs_surf.weights) == nurbs_surf.ctrlpts_size
    assert nurbs_surf.weights[5] == 1.0


@mark.parametrize(
    "param, res",
    [
        ((0.0, 0.0), (-25.0, -25.0, -10.0)),
        ((0.0, 0.2), (-25.0, -11.403, -3.385)),
        ((0.0, 1.0), (-25.0, 25.0, -10.0)),
        ((0.3, 0.0), (-7.006, -25.0, -5.725)),
        ((0.3, 0.4), [-7.006, -3.308, -6.265]),
        ((0.3, 1.0), [-7.006, 25.0, -5.725]),
        ((0.6, 0.0), (3.533, -25.0, -4.224)),
        ((0.6, 0.6), (3.533, 3.533, -6.801)),
        ((0.6, 1.0), (3.533, 25.0, -4.224)),
        ((1.0, 0.0), (25.0, -25.0, -10.0)),
        ((1.0, 0.8), (25.0, 11.636, -2.751)),
        ((1.0, 1.0), (25.0, 25.0, -10.0)),
    ],
)
def test_nurbs_surface_eval(nurbs_surf, param, res):
    evalpt = nurbs_surf.evaluate_single(param)
    assert abs(evalpt[0] - res[0]) < GEOMDL_DELTA
    assert abs(evalpt[1] - res[1]) < GEOMDL_DELTA
    assert abs(evalpt[2] - res[2]) < GEOMDL_DELTA


@mark.parametrize(
    "param, order, res",
    [
        (
            (0.0, 0.25),
            1,
            [
                [[-25.0, -9.0771, -2.3972], [5.5511e-15, 43.6910, 17.5411]],
                [[90.9090, 0.0, -15.0882], [-5.9750e-15, 0.0, -140.0367]],
            ],
        ),
        (
            (0.95, 0.75),
            2,
            [
                [[20.8948, 9.3097, -2.4845], [-1.1347e-14, 43.7672, -15.0153], [-5.0393e-30, 100.1022, -74.1165]],
                [
                    [76.2308, -1.6965e-15, 18.0372],
                    [9.8212e-15, -5.9448e-15, -158.5462],
                    [4.3615e-30, -2.4356e-13, -284.3037],
                ],
                [
                    [224.5342, -5.6794e-14, 93.3843],
                    [4.9856e-14, -4.0400e-13, -542.6274],
                    [2.2140e-29, -1.88662e-12, -318.8808],
                ],
            ],
        ),
    ],
)
def test_nurbs_surface_deriv(nurbs_surf, param, order, res):
    deriv = nurbs_surf.derivatives(*param, order=order)

    for computed, expected in zip(deriv, res):
        for idx in range(order + 1):
            for c, e in zip(computed[idx], expected[idx]):
                assert abs(c - e) < GEOMDL_DELTA


def test_surface_bounding_box(spline_surf):
    # Evaluate bounding box
    to_check = spline_surf.bbox

    # Evaluation result
    result = ((-25.0, -25.0, -10.0), (25.0, 25.0, 2.0))

    assert abs(to_check[0][0] - result[0][0]) < GEOMDL_DELTA
    assert abs(to_check[0][1] - result[0][1]) < GEOMDL_DELTA
    assert abs(to_check[0][2] - result[0][2]) < GEOMDL_DELTA
    assert abs(to_check[1][0] - result[1][0]) < GEOMDL_DELTA
    assert abs(to_check[1][1] - result[1][1]) < GEOMDL_DELTA
    assert abs(to_check[1][2] - result[1][2]) < GEOMDL_DELTA


def _make_unclamped_degree4_surface():
    surf = NURBS.Surface()
    surf.degree_u = 4
    surf.degree_v = 4
    ctrlpts = [[float(2 * u), float(2 * v), 0.0, 1.0] for v in range(6) for u in range(6)]
    surf.set_ctrlpts(ctrlpts, 6, 6)
    surf.knotvector_u = [0.0, 0.0, 0.0, 0.0, 0.25, 0.5, 0.75, 1.0, 1.0, 1.0, 1.0]
    surf.knotvector_v = [0.0, 0.0, 0.0, 0.0, 0.25, 0.5, 0.75, 1.0, 1.0, 1.0, 1.0]
    return surf


@mark.parametrize("param", [0.1, 0.9, float("nan")])
def test_split_surface_u_outside_unclamped_domain(param):
    surf = _make_unclamped_degree4_surface()
    with raises(GeomdlException, match="outside the u-domain"):
        operations.split_surface_u(surf, param)


@mark.parametrize("param", [0.1, 0.9, float("nan")])
def test_split_surface_v_outside_unclamped_domain(param):
    surf = _make_unclamped_degree4_surface()
    with raises(GeomdlException, match="outside the v-domain"):
        operations.split_surface_v(surf, param)


@mark.parametrize(
    "param_pair",
    [
        ([0.1, None], [1, 0]),
        ([0.75, None], [1, 0]),
        ([0.9, None], [1, 0]),
        ([None, 0.1], [0, 1]),
        ([None, 0.75], [0, 1]),
        ([None, 0.9], [0, 1]),
        ([float("nan"), None], [1, 0]),
    ],
)
def test_surface_insert_knot_outside_domain(param_pair):
    surf = _make_unclamped_degree4_surface()
    params, nums = param_pair
    with raises(GeomdlException, match="outside the"):
        operations.insert_knot(surf, params, nums)


def test_surface_insert_knot_at_unclamped_lower_domain_bound_preserves_geometry():
    surf = _make_unclamped_degree4_surface()
    before = surf.evaluate_single([0.5, 0.5])
    operations.insert_knot(surf, [0.25, 0.25], [1, 1])
    assert helpers.find_multiplicity(0.25, surf.knotvector_u) == 2
    assert helpers.find_multiplicity(0.25, surf.knotvector_v) == 2
    after = surf.evaluate_single([0.5, 0.5])
    for b, a in zip(before, after):
        assert abs(b - a) < GEOMDL_DELTA
    surf.evaluate()


def test_surface_insert_knot_invalid_v_does_not_mutate_u():
    surf = _make_unclamped_degree4_surface()
    kv_u_before = list(surf.knotvector_u)
    with raises(GeomdlException, match="outside the v-domain"):
        operations.insert_knot(surf, [0.5, 0.1], [1, 1])
    assert list(surf.knotvector_u) == kv_u_before
