"""Busca numérica de raízes, para equações sem solução exata."""

import math

from sympy import Symbol, lambdify

SEARCH_WINDOW = (-10, 10)
SAMPLES = 4001
TOLERANCE = 1e-9


def _evaluator(expr, x: Symbol):
    compiled = lambdify(x, expr, modules=["math", "sympy"])

    def evaluate(value: float):
        try:
            result = float(compiled(value))
        except (TypeError, ValueError, ZeroDivisionError, OverflowError):
            return None
        return result if math.isfinite(result) else None

    return evaluate


def _bisect(evaluate, left: float, right: float):
    f_left = evaluate(left)
    for _ in range(80):
        middle = (left + right) / 2
        f_middle = evaluate(middle)
        if f_middle is None:
            return None
        if f_middle == 0:
            return middle
        if (f_left < 0) == (f_middle < 0):
            left, f_left = middle, f_middle
        else:
            right = middle
    return (left + right) / 2


def find_roots(expr, x: Symbol, window: tuple = SEARCH_WINDOW) -> list[float]:
    """Raízes com troca de sinal. Raízes em que a função só toca o eixo escapam."""
    evaluate = _evaluator(expr, x)
    low, high = window
    step = (high - low) / (SAMPLES - 1)
    roots: list[float] = []

    def add(root):
        if root is None:
            return
        value = evaluate(root)
        # Uma assíntota também troca de sinal, mas ali a função não é pequena.
        if value is None or abs(value) > 1e-6:
            return
        root = 0.0 if abs(root) < TOLERANCE else root
        if not roots or abs(root - roots[-1]) > TOLERANCE * 10:
            roots.append(root)

    previous_x, previous = None, None
    for index in range(SAMPLES):
        current_x = low + index * step
        current = evaluate(current_x)
        if current == 0:
            add(current_x)
        elif current is not None and previous and (previous < 0) != (current < 0):
            add(_bisect(evaluate, previous_x, current_x))
        previous_x, previous = current_x, current
    return roots
