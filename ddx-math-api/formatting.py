import math
from typing import Any, Optional

from sympy import (
    FiniteSet,
    ImageSet,
    Interval,
    Matrix,
    S,
    Symbol,
    Union,
    latex,
    oo,
    simplify,
)
from sympy.printing.str import sstr


def to_text(value: Any) -> str:
    try:
        return sstr(value, full_prec=False)
    except Exception:
        return str(value)


def tx(value: Any) -> str:
    try:
        return latex(value, ln_notation=True)
    except Exception:
        return to_text(value)


def matrix_tex(M: Matrix, split: Optional[int] = None) -> str:
    if split is None:
        return tx(M)
    rows, cols = M.shape
    colspec = "c" * split + "|" + "c" * (cols - split)
    body = r" \\ ".join(" & ".join(tx(M[i, j]) for j in range(cols)) for i in range(rows))
    return r"\left[\begin{array}{" + colspec + "} " + body + r" \end{array}\right]"


def interval_text(interval: Interval) -> str:
    def edge(value) -> str:
        return to_text(value).replace("oo", "∞")

    left = "(" if interval.left_open or interval.start == -oo else "["
    right = ")" if interval.right_open or interval.end == oo else "]"
    return f"{left}{edge(interval.start)}, {edge(interval.end)}{right}"


def _merge_families(offsets: list, period) -> tuple[list, Any]:
    """Junta famílias igualmente espaçadas: 2kπ e 2kπ + π viram kπ."""
    offsets = sorted((simplify(offset % period) for offset in offsets), key=float)
    count = len(offsets)
    spacing = period / count
    if all(simplify(offsets[i] - offsets[0] - i * spacing) == 0 for i in range(count)):
        return offsets[:1], spacing
    return offsets, period


def describe_solutions(solutions: Any) -> Optional[list[tuple[str, str]]]:
    """Soluções como pares (texto, LaTeX), ou None se o conjunto não for simples."""
    if isinstance(solutions, FiniteSet):
        ordered = sorted(solutions, key=lambda v: (safe_real_number(v) is None, safe_real_number(v) or 0))
        return [(to_text(value), tx(value)) for value in ordered]

    families: dict[Any, list] = {}
    parts = solutions.args if isinstance(solutions, Union) else (solutions,)
    for part in parts:
        if not isinstance(part, ImageSet) or part.base_sets != (S.Integers,):
            return None
        n = part.lamda.variables[0]
        expr = part.lamda.expr.expand()
        period, offset = expr.coeff(n, 1), expr.coeff(n, 0)
        if simplify(expr - period * n - offset) != 0:
            return None
        if safe_real_number(period) is None or safe_real_number(offset) is None or period == 0:
            return None
        families.setdefault(abs(period), []).append(offset)

    k = Symbol("k")
    items = []
    for period, offsets in families.items():
        offsets, period = _merge_families(offsets, period)
        for offset in offsets:
            value = offset + k * period
            items.append((f"{to_text(value)}, k ∈ ℤ", rf"{tx(value)},\ k \in \mathbb{{Z}}"))
    return items


def safe_real_number(expr: Any) -> Optional[float]:
    try:
        n = complex(expr.evalf())
        if abs(n.imag) < 1e-9 and math.isfinite(n.real):
            return float(n.real)
        return None
    except Exception:
        return None


def try_build_point(func_expr, symbol: Symbol, x_value_expr) -> Optional[str]:
    try:
        y_expr = simplify(func_expr.subs(symbol, x_value_expr))
        if y_expr.is_Float and abs(y_expr) < 1e-6:
            y_expr = S.Zero
        return f"({to_text(x_value_expr)}, {to_text(y_expr)})"
    except Exception:
        return None
