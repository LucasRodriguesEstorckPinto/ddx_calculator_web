import json

import pytest
from sympy import E, Matrix, Symbol, cos, exp, log, oo, pi, sin, sqrt, tan

from parsing import InvalidInput, parse_math, parse_matrix, parse_point

x = Symbol("x")


@pytest.mark.parametrize(
    "text, expected",
    [
        ("x**2", x**2),
        ("x^2", x**2),
        ("2x^2 + 3x", 2 * x**2 + 3 * x),
        ("2(x + 1)", 2 * (x + 1)),
        ("sin(x)/x", sin(x) / x),
        ("  cos(x)  ", cos(x)),
        ("sen(x) + tg(x)", sin(x) + tan(x)),
        ("raiz(x)", sqrt(x)),
        ("ln(x)", log(x)),
        ("e**x", exp(x)),
        ("2e", 2 * E),
        ("2pi", 2 * pi),
        ("0.5x", 0.5 * x),
        ("1.5e2", 150.0),
    ],
)
def test_parse_math_accepts_valid_expressions(text, expected):
    assert parse_math(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        None,
        "x" * 301,
        "__import__(1)",
        "x.__class__",
        "().__class__.__bases__",
        "x$",
        "x'",
        'x"',
        "x[0]",
        "x; y",
        "x = 1",
        "lambda: 1",
        "x +* 3",
    ],
)
def test_parse_math_rejects_invalid_or_dangerous_input(text):
    with pytest.raises(InvalidInput):
        parse_math(text)


@pytest.mark.parametrize("text", ["oo", "inf", "+inf", "INF", "∞", "infinity"])
def test_parse_point_positive_infinity(text):
    assert parse_point(text) == oo


@pytest.mark.parametrize("text", ["-oo", "-inf", "-infinity"])
def test_parse_point_negative_infinity(text):
    assert parse_point(text) == -oo


def test_parse_point_regular_value():
    assert parse_point("3") == 3


def test_parse_matrix_reads_grid_and_treats_blank_cells_as_zero():
    matrix = parse_matrix(json.dumps([["1", ""], [" ", "x"]]))
    assert matrix == Matrix([[1, 0], [0, x]])


@pytest.mark.parametrize(
    "raw",
    [
        "not json",
        "[]",
        "{}",
        "5",
        "[[]]",
        "[1, 2]",
        json.dumps([["1", "2"], ["3"]]),
        json.dumps([["1"]] * 9),
        json.dumps([["1"] * 9]),
        json.dumps([["__import__(1)"]]),
    ],
)
def test_parse_matrix_rejects_malformed_input(raw):
    with pytest.raises(InvalidInput):
        parse_matrix(raw)


@pytest.mark.parametrize(
    "text",
    [
        "eval(chr(55)+chr(42)+chr(54))",
        "exec(chr(49))",
        "open",
        "len(dir())",
        "x.free_symbols",
        "x .free_symbols",
        "1 .real",
        "x if x else x",
        "True",
        "(1, x)",
        "sin",
    ],
)
def test_expressions_cannot_reach_python(text):
    try:
        parsed = parse_math(text)
    except InvalidInput:
        return
    assert parsed == Symbol(text)


def test_unknown_functions_are_named_in_the_error():
    with pytest.raises(InvalidInput, match="Função desconhecida: foo"):
        parse_math("foo(x)")


def test_functions_without_parentheses_are_explained():
    with pytest.raises(InvalidInput, match="precisa de parênteses"):
        parse_math("sen x")


def test_chosen_variable_wins_over_a_constant():
    assert parse_math("e**2", variable="e") == Symbol("e") ** 2


def test_real_symbols_simplify_absolute_values():
    assert parse_math("sqrt(x**2)", real=True) == abs(Symbol("x", real=True))
