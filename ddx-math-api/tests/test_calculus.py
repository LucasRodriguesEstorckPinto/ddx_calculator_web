import pytest
from sympy import Symbol, exp, simplify, sin, sqrt, sympify

from calculus import derivative_rule, integral_rule

x = Symbol("x")


def equivalent(actual, expected):
    left, right = sympify(actual), sympify(expected)
    return left == right or simplify(left - right) == 0


@pytest.mark.parametrize(
    "expression, order, expected",
    [
        ("x**3 - 3*x + 1", 1, "3*x**2 - 3"),
        ("x**2", 2, "2"),
        ("sin(x)", 4, "sin(x)"),
        ("x**6", 5, "720*x"),
        ("x**6", 0, "6*x**5"),
        ("x**6", 99, "720*x"),
        ("2x^2 + 3x", 1, "4*x + 3"),
        ("exp(2*x)", 1, "2*exp(2*x)"),
    ],
)
def test_derivative(calculate, expression, order, expected):
    data = calculate(operation="Derivada", expression=expression, order=order)
    assert data["success"] is True
    assert equivalent(data["result"], expected)


@pytest.mark.parametrize(
    "expression, rule",
    [
        ("x**3 - 3*x + 1", "regra da soma"),
        ("x**2*sin(x)", "regra do produto"),
        ("sin(x)/x", "regra do quociente"),
        ("exp(2*x)", "regra da cadeia"),
        ("1/x", "regra da potência"),
    ],
)
def test_derivative_steps_name_the_rule_used(calculate, expression, rule):
    data = calculate(operation="Derivada", expression=expression)
    assert any(rule in item["title"].lower() for item in data["steps"])


def test_derivative_uses_chosen_variable(calculate):
    data = calculate(operation="Derivada", expression="t**2", variable="t")
    assert equivalent(data["result"], "2*t")


@pytest.mark.parametrize("variable", ["x; y", "1x", "a" * 17, "x__y", "x y", "x.y"])
def test_invalid_variable_names_are_rejected(calculate, variable):
    data = calculate(operation="Derivada", expression="x", variable=variable)
    assert data["success"] is False


def test_blank_variable_defaults_to_x(calculate):
    data = calculate(operation="Derivada", expression="x**2", variable="  ")
    assert equivalent(data["result"], "2*x")


def test_indefinite_integral_appends_constant(calculate):
    data = calculate(operation="Integral", expression="2*x")
    assert data["result"].endswith(" + C")
    assert equivalent(data["result"].removesuffix(" + C"), "x**2")
    assert data["latex"].endswith("+ C")


@pytest.mark.parametrize(
    "expression, lower, upper, expected",
    [
        ("x**2", "0", "3", "9"),
        ("exp(-x)", "0", "oo", "1"),
        ("1/x**2", "1", "oo", "1"),
        ("sin(x)", "0", "pi", "2"),
    ],
)
def test_definite_integral(calculate, expression, lower, upper, expected):
    data = calculate(
        operation="Integral",
        expression=expression,
        definite_integral=True,
        lower_bound=lower,
        upper_bound=upper,
    )
    assert equivalent(data["result"], expected)


@pytest.mark.parametrize("bounds", [{}, {"lower_bound": "0"}, {"upper_bound": "1"}])
def test_definite_integral_requires_both_bounds(calculate, bounds):
    data = calculate(
        operation="Integral", expression="x", definite_integral=True, **bounds
    )
    assert data["success"] is False


def test_integral_without_elementary_antiderivative_reports_error(calculate):
    data = calculate(operation="Integral", expression="x**x")
    assert data["success"] is False
    assert "antiderivada" in data["error"]


def test_integral_steps_split_sums_term_by_term(calculate):
    data = calculate(operation="Integral", expression="x**2 + sin(x)")
    titles = [item["title"] for item in data["steps"]]
    assert "Regra da potência" in titles
    assert "Integral trigonométrica básica" in titles


@pytest.mark.parametrize(
    "expression, point, direction, expected",
    [
        ("sin(x)/x", "0", "both", "1"),
        ("(x**2 - 1)/(x - 1)", "1", "both", "2"),
        ("1/x", "0", "+", "oo"),
        ("1/x", "0", "-", "-oo"),
        ("(2*x + 1)/(x + 3)", "oo", "+", "2"),
        ("exp(-x)", "oo", "both", "0"),
        ("1/x**2", "0", "both", "oo"),
        ("-1/x**2", "0", "both", "-oo"),
    ],
)
def test_limit(calculate, expression, point, direction, expected):
    data = calculate(
        operation="Limite", expression=expression, point=point, direction=direction
    )
    assert data["success"] is True
    assert equivalent(data["result"], expected)


def test_two_sided_limit_with_different_sides_does_not_exist(calculate):
    data = calculate(operation="Limite", expression="1/x", point="0", direction="both")
    assert data["success"] is True
    assert "não existe" in data["result"]


def test_limit_requires_a_point(calculate):
    assert calculate(operation="Limite", expression="x")["success"] is False


def test_roots(calculate):
    data = calculate(operation="Raízes", expression="x**2 - 5*x + 6")
    assert data["result"].splitlines() == ["x = 2", "x = 3"]


def test_roots_when_there_are_no_real_solutions(calculate):
    data = calculate(operation="Raízes", expression="x**2 + 1")
    assert data["result"] == "Não há raízes reais."


def test_tangent_line(calculate):
    data = calculate(operation="Reta Tangente", expression="x**2", point="2")
    assert data["result"] == "y = 4*x - 4"
    assert len(data["steps"]) == 5


def test_tangent_line_requires_a_point(calculate):
    assert calculate(operation="Reta Tangente", expression="x**2")["success"] is False


def test_tangent_line_fails_where_derivative_is_undefined(calculate):
    data = calculate(operation="Reta Tangente", expression="sqrt(x)", point="0")
    assert data["success"] is False


def test_function_study_classifies_extrema(calculate):
    data = calculate(operation="Estudo de Função", expression="x**3 - 3*x + 1")
    analysis = data["analysis"]
    assert analysis["local_maxima"] == ["(-1, 3)"]
    assert analysis["local_minima"] == ["(1, -1)"]
    assert sorted(analysis["critical_points"]) == ["-1", "1"]


def test_function_study_of_constant(calculate):
    data = calculate(operation="Estudo de Função", expression="5")
    assert data["success"] is True
    assert data["analysis"]["first_derivative"] == "0"


def test_function_study_rejects_multiple_variables(calculate):
    data = calculate(operation="Estudo de Função", expression="x*y")
    assert data["success"] is False


def test_unknown_operation_is_rejected(calculate):
    data = calculate(operation="Inexistente", expression="x")
    assert data["success"] is False
    assert "não suportada" in data["error"]


@pytest.mark.parametrize(
    "term, rule",
    [
        (sin(x), "Derivada de função elementar"),
        (x**3, "Regra da potência"),
        (sqrt(x) * exp(x), "Regra do produto"),
    ],
)
def test_derivative_rule_naming(term, rule):
    assert derivative_rule(term, x) == rule


def test_integral_rule_naming():
    assert integral_rule(1 / x, x) == "Integral de 1/x (logaritmo)"
    assert integral_rule(x**3, x) == "Regra da potência"
    assert integral_rule(exp(x), x) == "Integral da exponencial"


@pytest.mark.parametrize(
    "expression, expected",
    [
        ("1/x", "log(Abs(x)) + C"),
        ("tan(x)", "-log(Abs(cos(x))) + C"),
        ("log(x)", "x*(log(x) - 1) + C"),
        ("1/(x*log(x))", "log(Abs(log(x))) + C"),
        ("2*x/(x**2 + 1)", "log(x**2 + 1) + C"),
    ],
)
def test_logarithms_in_antiderivatives_use_absolute_value(calculate, expression, expected):
    assert calculate(operation="Integral", expression=expression)["result"] == expected


@pytest.mark.parametrize(
    "expression, lower, upper",
    [("1/x", "-1", "1"), ("1/x**2", "-1", "1"), ("1/x**3", "-1", "1"), ("1/x", "1", "oo")],
)
def test_divergent_integrals_are_reported(calculate, expression, lower, upper):
    data = calculate(
        operation="Integral",
        expression=expression,
        definite_integral=True,
        lower_bound=lower,
        upper_bound=upper,
    )
    assert "diverge" in data["result"]


def test_convergent_improper_integral_and_negative_interval(calculate):
    options = {"operation": "Integral", "definite_integral": True}
    improper = calculate(expression="1/sqrt(x)", lower_bound="0", upper_bound="1", **options)
    negative = calculate(expression="1/x", lower_bound="-2", upper_bound="-1", **options)
    assert improper["result"] == "2"
    assert negative["result"] == "-log(2)"


def test_integral_outside_the_real_domain_is_an_error(calculate):
    data = calculate(
        operation="Integral",
        expression="log(x)",
        definite_integral=True,
        lower_bound="-1",
        upper_bound="1",
    )
    assert data["success"] is False


@pytest.mark.parametrize(
    "expression, expected",
    [
        ("cos(x) - x", "x ≈ 0.73908513"),
        ("sin(x)", "x = pi*k, k ∈ ℤ"),
        ("0*x", "Todo número real é raiz."),
    ],
)
def test_roots_are_readable(calculate, expression, expected):
    assert calculate(operation="Raízes", expression=expression)["result"] == expected


@pytest.mark.parametrize(
    "expression, expected",
    [("sen(x)", "cos(x)"), ("e**x", "exp(x)"), ("Abs(x)", "sign(x)"), ("exp(-x)", "-exp(-x)")],
)
def test_derivative_notation(calculate, expression, expected):
    assert calculate(operation="Derivada", expression=expression)["result"] == expected


def test_other_symbols_trigger_a_warning(calculate):
    warned = calculate(operation="Derivada", expression="xy")
    plain = calculate(operation="Derivada", expression="x**2")
    assert "xy" in warned["steps"][0]["note"]
    assert plain["steps"][0]["title"] == "Função"


def test_exponential_uses_the_chain_rule(calculate):
    titles = [s["title"] for s in calculate(operation="Derivada", expression="exp(-x)")["steps"]]
    assert "Derivada: regra da cadeia" in titles


@pytest.mark.parametrize(
    "expression, fragments",
    [
        ("x**2*sin(x)", ["u = x^{2}", "v' = "]),
        ("sin(x)/x", ["v = x", "u' = "]),
        ("exp(-x)", ["g(u) = e^{u}", "u' = -1"]),
    ],
)
def test_derivative_rules_identify_their_parts(calculate, expression, fragments):
    steps = calculate(operation="Derivada", expression=expression)["steps"]
    parts = next(item for item in steps if item["title"] == "Identificar as partes")
    assert all(fragment in parts["latex"] for fragment in fragments)


@pytest.mark.parametrize(
    "expression, point, fragment",
    [("sin(1/x)", "0", "oscila"), ("sin(x)", "oo", "oscila"), ("sqrt(x)", "-1", "números reais")],
)
def test_limits_that_do_not_exist(calculate, expression, point, fragment):
    data = calculate(operation="Limite", expression=expression, point=point, direction="both")
    assert data["result"].startswith("O limite não existe")
    assert fragment in data["result"]


@pytest.mark.parametrize("expression, continuous", [("floor(x)", False), ("x**2", True)])
def test_continuity_is_only_claimed_when_true(calculate, expression, continuous):
    data = calculate(operation="Limite", expression=expression, point="2", direction="+")
    assert ("é contínua" in data["steps"][1]["note"] and "não é" not in data["steps"][1]["note"]) is continuous


@pytest.mark.parametrize(
    "expression, expected",
    [
        ("x**4", {"local_minima": ["(0, 0)"], "inflection_candidates": []}),
        ("x**3", {"local_minima": [], "inflection_candidates": ["0"], "increasing_intervals": ["(-∞, ∞)"]}),
        ("Abs(x)", {"local_minima": ["(0, 0)"], "critical_points": ["0"]}),
        ("(x**2-1)/(x-1)", {"vertical_asymptotes": [], "removable_discontinuities": ["1"]}),
        ("sin(x)/x", {"vertical_asymptotes": [], "removable_discontinuities": ["0"]}),
        ("log(x)", {"domain": "(0, ∞)", "decreasing_intervals": [], "vertical_asymptotes": ["0"]}),
        ("1/x", {"inflection_candidates": [], "domain": "(-∞, 0) ∪ (0, ∞)"}),
        ("sqrt(x)", {"critical_points": [], "domain": "[0, ∞)"}),
        ("x**(2/3)", {"domain": "[0, ∞)"}),
        ("cos(x)", {"local_maxima": ["(0, 1)"], "local_minima": ["(pi, -1)"]}),
        ("sin(x)", {"inflection_candidates": ["0", "pi"], "local_maxima": ["(pi/2, 1)"]}),
        ("tan(x)", {"inflection_candidates": ["0"], "vertical_asymptotes": ["pi/2"]}),
    ],
)
def test_function_study(calculate, expression, expected):
    analysis = calculate(operation="Estudo de Função", expression=expression)["analysis"]
    assert {key: analysis[key] for key in expected} == expected


def test_function_study_says_when_it_is_approximate(calculate):
    analysis = calculate(operation="Estudo de Função", expression="x**4 - x + cos(x)")["analysis"]
    assert "aproximados" in analysis["mode_message"]
    assert analysis["local_minima"] == ["(0.749025, 0.298092)"]


def test_approximate_study_keeps_minima_at_kinks(calculate):
    analysis = calculate(operation="Estudo de Função", expression="Abs(sin(x))")["analysis"]
    assert "(0, 0)" in analysis["local_minima"]
    assert "(1.5708, 1.0)" in analysis["local_maxima"]
