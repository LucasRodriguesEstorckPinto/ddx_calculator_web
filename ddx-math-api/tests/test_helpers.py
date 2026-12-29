import pytest
from sympy import FiniteSet, Integer, Interval, Matrix, S, Symbol, oo, sin, solveset, tan

from formatting import (
    describe_solutions,
    interval_text,
    matrix_tex,
    safe_real_number,
    to_text,
    try_build_point,
)
from linear_algebra import gauss_jordan, row_op_text
from numeric import find_roots

x = Symbol("x")


def test_describe_solutions_sorts_finite_sets():
    assert [text for text, _ in describe_solutions(FiniteSet(3, -1, 2))] == ["-1", "2", "3"]


def test_describe_solutions_merges_periodic_families():
    items = describe_solutions(solveset(sin(x), x, S.Reals))
    assert [text for text, _ in items] == ["pi*k, k ∈ ℤ"]


def test_describe_solutions_gives_up_on_other_sets():
    assert describe_solutions(Interval(0, 1)) is None


@pytest.mark.parametrize(
    "interval, expected",
    [
        (Interval(-oo, oo), "(-∞, ∞)"),
        (Interval(0, 1), "[0, 1]"),
        (Interval.Lopen(0, 1), "(0, 1]"),
    ],
)
def test_interval_text(interval, expected):
    assert interval_text(interval) == expected


def test_find_roots_ignores_asymptotes():
    assert find_roots(1 / x, x) == []
    assert len(find_roots(tan(x) - x, x)) == 5


def test_safe_real_number():
    assert safe_real_number(Integer(3)) == 3.0
    assert safe_real_number(S.ImaginaryUnit) is None
    assert safe_real_number(oo) is None
    assert safe_real_number("not an expression") is None


def test_try_build_point():
    assert try_build_point(x**2, x, Integer(3)) == "(3, 9)"
    assert try_build_point(x**2, x, object()) is None


def test_to_text_falls_back_to_str():
    class Broken:
        def __str__(self):
            return "broken"

    assert to_text(Broken()) == "broken"


def test_matrix_tex_draws_augmentation_bar():
    tex = matrix_tex(Matrix([[1, 2, 3], [4, 5, 6]]), split=2)
    assert "{cc|c}" in tex
    assert "&" in tex


@pytest.mark.parametrize(
    "factor_value, expected",
    [
        (Integer(3), "L2 ← L2 − (3)·L1"),
        (Integer(1), "L2 ← L2 − L1"),
        (Integer(-2), "L2 ← L2 + (2)·L1"),
    ],
)
def test_row_op_text(factor_value, expected):
    assert row_op_text(1, 0, factor_value) == expected


def test_gauss_jordan_returns_pivots_and_rref():
    matrix = Matrix([[1, 2, 3], [2, 4, 7]])
    final, pivots, steps = gauss_jordan(matrix)
    assert final == matrix.rref()[0]
    assert pivots == [0, 2]
    assert steps


def test_function_study_of_rational_function(calculate):
    data = calculate(operation="Estudo de Função", expression="1/x")
    analysis = data["analysis"]
    assert analysis["vertical_asymptotes"] == ["0"]
    assert analysis["decreasing_intervals"]
    assert analysis["concave_up_intervals"]
    assert analysis["concave_down_intervals"]


def test_function_study_with_non_finite_critical_points(calculate):
    data = calculate(operation="Estudo de Função", expression="sin(x)")
    assert data["success"] is True
    assert data["analysis"]["first_derivative"] == "cos(x)"
