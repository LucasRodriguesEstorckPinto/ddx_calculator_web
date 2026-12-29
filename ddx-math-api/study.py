"""Estudo de função real de uma variável."""

from typing import Optional

from sympy import (
    Abs,
    DiracDelta,
    FiniteSet,
    Float,
    Interval,
    Lt,
    Pow,
    S,
    Symbol,
    Union,
    diff,
    limit,
    nan,
    oo,
    periodicity,
    sign,
    simplify,
    solveset,
    zoo,
)
from sympy.calculus.singularities import singularities
from sympy.calculus.util import continuous_domain

from formatting import interval_text, safe_real_number, to_text, try_build_point
from numeric import SEARCH_WINDOW, find_roots

EXACT_MESSAGE = "Estudo de função calculado no domínio real."


class Unsolved(Exception):
    """O SymPy não descreveu o conjunto de forma finita."""


def as_intervals(region) -> list[Interval]:
    if region == S.Reals:
        return [Interval(-oo, oo)]
    if region.is_empty:
        return []
    parts = region.args if isinstance(region, Union) else (region,)
    if not all(isinstance(part, (Interval, FiniteSet)) for part in parts):
        raise Unsolved
    intervals = [part for part in parts if isinstance(part, Interval)]
    return sorted(intervals, key=lambda part: float(part.start))


def _finite_points(points) -> list:
    if points.is_empty:
        return []
    if not isinstance(points, FiniteSet):
        raise Unsolved
    values = [point for point in points if safe_real_number(point) is not None]
    return sorted(values, key=safe_real_number)


def _zeros(expr, x: Symbol, region) -> list:
    if expr == 0 or not expr.has(x):
        return []
    # sign(u) e |u| se anulam onde u se anula, e u é mais fácil de resolver.
    expr = expr.func(*(f.args[0] if isinstance(f, (Abs, sign)) else f for f in expr.args)) if expr.is_Mul else expr
    try:
        return _finite_points(solveset(expr, x, domain=region))
    except (NotImplementedError, ValueError, TypeError) as exc:
        raise Unsolved from exc


def _kinks(expr, x: Symbol, region) -> list:
    """Pontos do domínio em que a derivada pode não existir."""
    points = set()
    for atom in expr.atoms(Abs, sign):
        points.update(_zeros(atom.args[0], x, region))
    try:
        broken = region - continuous_domain(diff(expr, x), x, region)
        points.update(_finite_points(broken))
    except (NotImplementedError, ValueError, TypeError):
        pass
    return [point for point in points if region.contains(point) == True]  # noqa: E712


def _inside(point, pieces: list[Interval]) -> bool:
    return any(piece.interior.contains(point) == True for piece in pieces)  # noqa: E712


def _between(left, right):
    if left == -oo and right == oo:
        return S.Zero
    if left == -oo:
        return right - 1
    if right == oo:
        return left + 1
    return (left + right) / 2


def _sign_at(expr, x: Symbol, point) -> int:
    value = safe_real_number(expr.subs(x, point))
    if value is None or value == 0:
        return 0
    return 1 if value > 0 else -1


def sign_chart(expr, x: Symbol, pieces: list[Interval], cuts: list) -> list[tuple]:
    """Divide cada intervalo nos cortes e mede o sinal da expressão em cada parte."""
    chart = []
    for piece in pieces:
        inside = [cut for cut in cuts if piece.start < cut and Lt(cut, piece.end) == True]  # noqa: E712
        edges = [piece.start, *sorted(inside, key=safe_real_number), piece.end]
        for left, right in zip(edges, edges[1:]):
            chart.append((left, right, _sign_at(expr, x, _between(left, right))))
    return chart


def _select(chart: list[tuple], wanted: int, joints: list) -> list[str]:
    """Une partes vizinhas de mesmo sinal quando o ponto comum está em joints."""
    merged: list[list] = []
    for left, right, found in chart:
        if found != wanted:
            continue
        if merged and merged[-1][1] == left and left in joints:
            merged[-1][1] = right
        else:
            merged.append([left, right])
    return [interval_text(Interval.open(left, right)) for left, right in merged]


def _sign_changes(chart: list[tuple], wrap: bool = False) -> dict:
    """Pontos em que o sinal troca. Com wrap, o fim do período emenda no começo."""
    changes = {}
    if wrap and chart and chart[-1][2] * chart[0][2] < 0:
        changes[chart[0][0]] = chart[-1][2]
    for (_, end, before), (start, _, after) in zip(chart, chart[1:]):
        if end == start and before * after < 0:
            changes[start] = before
    return changes


def _side_limits(expr, x: Symbol, point, pieces: list[Interval]) -> list:
    sides = []
    if any(piece.start == point for piece in pieces):
        sides.append(limit(expr, x, point, dir="+"))
    if any(piece.end == point for piece in pieces):
        sides.append(limit(expr, x, point, dir="-"))
    return sides


def classify_gaps(expr, x: Symbol, pieces: list[Interval]) -> tuple[list, list]:
    """Separa as bordas do domínio em assíntotas verticais e furos removíveis."""
    asymptotes, removable = [], []
    borders = {edge for piece in pieces for edge in (piece.start, piece.end)} - {oo, -oo}
    for point in sorted(borders, key=safe_real_number):
        if any(piece.contains(point) == True for piece in pieces):  # noqa: E712
            continue
        try:
            sides = _side_limits(expr, x, point, pieces)
        except (NotImplementedError, ValueError):
            continue
        if any(side in (oo, -oo, zoo) for side in sides):
            asymptotes.append(point)
        elif len(sides) == 2 and sides[0] == sides[1] and sides[0].is_finite:
            removable.append(point)
    return asymptotes, removable


def _fractional_powers(expr, x: Symbol) -> list:
    """Potências como u**(2/3), que o SymPy só trata como reais para u ≥ 0."""
    return [
        power
        for power in expr.atoms(Pow)
        if power.base.has(x) and power.exp.is_Rational and power.exp.q % 2 == 1 and power.exp.q > 1
    ]


def real_domain(expr, x: Symbol, region=S.Reals):
    domain = continuous_domain(expr, x, region)
    for power in _fractional_powers(expr, x):
        domain = domain.intersect(solveset(power.base >= 0, x, domain=S.Reals))
    if domain == region:
        # continuous_domain simplifica alguns quocientes e perde o furo.
        holes = singularities(expr, x, domain=region)
        if isinstance(holes, FiniteSet):
            domain = domain - holes
    return domain


def _empty_analysis(f1, f2) -> dict:
    return {
        "mode_message": EXACT_MESSAGE,
        "domain": "",
        "domain_intervals": [],
        "first_derivative": to_text(f1),
        "second_derivative": to_text(f2),
        "critical_points": [],
        "stationary_points": [],
        "inflection_candidates": [],
        "singularities": [],
        "removable_discontinuities": [],
        "increasing_intervals": [],
        "decreasing_intervals": [],
        "concave_up_intervals": [],
        "concave_down_intervals": [],
        "local_maxima": [],
        "local_minima": [],
        "vertical_asymptotes": [],
    }


def _without_deltas(expr):
    return expr.replace(DiracDelta, lambda *args: S.Zero)


def _fill(analysis: dict, expr, f1, f2, x: Symbol, pieces: list[Interval], zeros1, zeros2, kinks, period=None):
    if period is not None:
        # O fim do período é o mesmo ponto que o começo.
        zeros1, zeros2, kinks = (
            [point for point in points if point != period] for points in (zeros1, zeros2, kinks)
        )
    wrap = period is not None and any(piece.contains(0) == True for piece in pieces)  # noqa: E712
    kinks = [point for point in kinks if _inside(point, pieces) or (wrap and point == 0)]
    cuts1 = sorted({*zeros1, *kinks}, key=safe_real_number)
    cuts2 = sorted({*zeros2, *kinks}, key=safe_real_number)
    slope = sign_chart(f1, x, pieces, cuts1)
    bend = sign_chart(f2, x, pieces, cuts2)

    analysis["critical_points"] = [to_text(point) for point in cuts1]
    points = {point: try_build_point(expr, x, point) for point in cuts1}
    analysis["stationary_points"] = [points[p] for p in cuts1 if p in zeros1 and points[p]]
    for point, before in _sign_changes(slope, wrap).items():
        key = "local_maxima" if before > 0 else "local_minima"
        if points.get(point):
            analysis[key].append(points[point])

    analysis["inflection_candidates"] = [
        to_text(point)
        for point in sorted(_sign_changes(bend, wrap), key=safe_real_number)
        if point in zeros2 and point not in kinks
    ]
    smooth = [point for point in cuts2 if point not in kinks]
    analysis["increasing_intervals"] = _select(slope, 1, cuts1)
    analysis["decreasing_intervals"] = _select(slope, -1, cuts1)
    analysis["concave_up_intervals"] = _select(bend, 1, smooth)
    analysis["concave_down_intervals"] = _select(bend, -1, smooth)

    asymptotes, removable = classify_gaps(expr, x, pieces)
    analysis["vertical_asymptotes"] = [to_text(point) for point in asymptotes]
    analysis["removable_discontinuities"] = [to_text(point) for point in removable]
    analysis["singularities"] = [to_text(point) for point in sorted(asymptotes + removable, key=safe_real_number)]


def _describe_domain(analysis: dict, expr, x: Symbol, region) -> list[Interval]:
    pieces = as_intervals(real_domain(expr, x, region))
    analysis["domain_intervals"] = [interval_text(piece) for piece in pieces]
    analysis["domain"] = " ∪ ".join(analysis["domain_intervals"]) or "∅"
    return pieces


def _exact(analysis: dict, expr, f1, f2, x: Symbol, region, period=None) -> None:
    pieces = _describe_domain(analysis, expr, x, region)
    domain = Union(*pieces)
    kinks = _kinks(expr, x, domain)
    _fill(analysis, expr, f1, f2, x, pieces, _zeros(f1, x, domain), _zeros(f2, x, domain), kinks, period)


def _numeric(analysis: dict, expr, f1, f2, x: Symbol) -> None:
    low, high = SEARCH_WINDOW
    pieces = _describe_domain(analysis, expr, x, Interval(low, high))

    try:
        kinks = _kinks(expr, x, Union(*pieces))
    except Unsolved:
        kinks = []

    def inside(roots):
        # Um zero que coincide com uma quina já conta como quina.
        values = [Float(root, 6) for root in roots if all(abs(root - kink) > 1e-4 for kink in kinks)]
        return [value for value in values if _inside(value, pieces)]

    _fill(analysis, expr, f1, f2, x, pieces, inside(find_roots(f1, x)), inside(find_roots(f2, x)), kinks)


def _period(expr, x: Symbol) -> Optional[object]:
    try:
        period = periodicity(expr, x)
    except (NotImplementedError, ValueError, TypeError, AttributeError):
        return None
    return period if period not in (None, S.Zero, nan) and period.is_finite else None


def analyze_function(expr, x: Symbol) -> dict:
    f1 = _without_deltas(simplify(diff(expr, x)))
    f2 = _without_deltas(simplify(diff(f1, x)))

    attempts = []
    period = _period(expr, x)
    if period is not None:
        window = Interval(0, period)
        attempts.append(
            (
                f"Função periódica: estudo feito em um período, {interval_text(window)}. "
                f"O comportamento se repete a cada {to_text(period)}.",
                lambda analysis: _exact(analysis, expr, f1, f2, x, window, period),
            )
        )
    else:
        attempts.append(
            (EXACT_MESSAGE, lambda analysis: _exact(analysis, expr, f1, f2, x, S.Reals))
        )
    low, high = SEARCH_WINDOW
    attempts.append(
        (
            f"Sem solução exata: valores aproximados, calculados apenas em [{low}, {high}].",
            lambda analysis: _numeric(analysis, expr, f1, f2, x),
        )
    )

    for message, attempt in attempts:
        analysis = _empty_analysis(f1, f2)
        analysis["mode_message"] = message
        if _fractional_powers(expr, x):
            analysis["mode_message"] += " Raízes de índice ímpar são tratadas só onde o radicando é ≥ 0."
        try:
            attempt(analysis)
            return analysis
        except (Unsolved, NotImplementedError, ValueError, TypeError, AttributeError):
            continue

    analysis = _empty_analysis(f1, f2)
    analysis["mode_message"] = (
        "Estudo parcial: só foi possível calcular as derivadas desta função."
    )
    return analysis
