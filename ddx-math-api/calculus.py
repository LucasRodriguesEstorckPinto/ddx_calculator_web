import re

from sympy import (
    Abs,
    AccumBounds,
    Derivative,
    DiracDelta,
    Eq,
    FiniteSet,
    Float,
    Integral,
    Interval,
    S,
    Symbol,
    diff,
    factor,
    fraction,
    integrate,
    limit,
    log,
    nan,
    oo,
    simplify,
    solveset,
    zoo,
)
from sympy.calculus.singularities import singularities

from formatting import describe_solutions, safe_real_number, to_text, tx
from numeric import SEARCH_WINDOW, find_roots
from parsing import InvalidInput, parse_math, parse_point
from responses import fail, ok, step
from schemas import CalculateRequest
from study import analyze_function

DIVERGES = "A integral diverge (não tem valor finito)."


def derivative_rule(term, x: Symbol) -> str:
    if not term.has(x):
        return "Derivada de constante"
    if term == x:
        return "Derivada de x"
    if term.is_Add:
        return "Regra da soma"
    if term.is_Pow and term.as_base_exp()[0] == x and not term.as_base_exp()[1].has(x):
        return "Regra da potência"
    if len(term.args) == 1 and term.args[0] == x:
        return "Derivada de função elementar"
    coef, rest = term.as_independent(x)
    if coef != 1 and rest != 1:
        return "Constante multiplicativa sai da derivada"
    _, den = fraction(term, exact=True)
    if den.has(x):
        return "Regra do quociente"
    if term.is_Mul:
        return "Regra do produto"
    if term.is_Pow:
        base, exp = term.as_base_exp()
        if base == x and not exp.has(x):
            return "Regra da potência"
        if not exp.has(x):
            return "Regra da potência com cadeia"
        return "Derivada exponencial generalizada"
    return "Regra da cadeia"


def _parts_step(names: str, x: Symbol, **parts) -> dict:
    values = ",\\quad ".join(f"{name} = {tx(part)}" for name, part in parts.items())
    slopes = ",\\quad ".join(f"{name}' = {tx(diff(part, x))}" for name, part in parts.items())
    return step(
        "Identificar as partes",
        rf"{values} \;\Rightarrow\; {slopes}",
        f"{names}, com derivadas em relação a {to_text(x)}.",
    )


def rule_details(term, x: Symbol) -> list:
    """Mostra u, v e suas derivadas nas regras do produto, do quociente e da cadeia."""
    rule = derivative_rule(term, x)
    if rule == "Constante multiplicativa sai da derivada":
        return rule_details(term.as_independent(x)[1], x)

    if rule == "Regra do produto":
        coef, rest = term.as_independent(x, as_Add=False)
        first, *others = rest.args if rest.is_Mul else (rest,)
        u, v = coef * first, rest.func(*others)
        return [
            _parts_step("Fatores do produto", x, u=u, v=v),
            step(
                "Substituir em u'v + uv'",
                rf"\left({tx(diff(u, x))}\right)\left({tx(v)}\right) + \left({tx(u)}\right)\left({tx(diff(v, x))}\right)",
            ),
        ]

    if rule == "Regra do quociente":
        u, v = fraction(term, exact=True)
        return [
            _parts_step("Numerador e denominador", x, u=u, v=v),
            step(
                "Substituir em (u'v − uv') / v²",
                rf"\frac{{\left({tx(diff(u, x))}\right)\left({tx(v)}\right) - \left({tx(u)}\right)\left({tx(diff(v, x))}\right)}}{{\left({tx(v)}\right)^2}}",
            ),
        ]

    inner = None
    if rule == "Regra da cadeia" and len(term.args) == 1:
        inner = term.args[0]
    elif rule == "Regra da potência com cadeia":
        inner = term.as_base_exp()[0]
    if inner is None or inner == x:
        return []

    u = Symbol("u", real=True)
    outer = term.func(u) if rule == "Regra da cadeia" else u ** term.as_base_exp()[1]
    slope = diff(outer, u)
    if slope.has(Derivative, DiracDelta):
        return []
    return [
        step(
            "Identificar as partes",
            rf"g(u) = {tx(outer)},\quad u = {tx(inner)} \;\Rightarrow\; g'(u) = {tx(slope)},\quad u' = {tx(diff(inner, x))}",
            "Função de fora g e função de dentro u.",
        ),
        step(
            "Substituir em g'(u)·u'",
            rf"\left({tx(slope.subs(u, inner))}\right)\left({tx(diff(inner, x))}\right)",
        ),
    ]


def derivative_steps(expr, x: Symbol, order: int) -> tuple:
    steps = [step("Função", rf"f({tx(x)}) = {tx(expr)}")]
    current = expr
    for k in range(1, order + 1):
        nxt = diff(current, x)
        label = "f'" if k == 1 else (f"f^{{({k})}}")
        label_text = "Derivada" if order == 1 else f"Derivada de ordem {k}"
        if current.is_Add and len(current.args) <= 8:
            pieces = " + ".join(rf"\frac{{d}}{{d{tx(x)}}}\left({tx(t)}\right)" for t in current.args)
            steps.append(step(f"{label_text}: regra da soma", rf"\frac{{d}}{{d{tx(x)}}}\left({tx(current)}\right) = {pieces}"))
            for t in current.args:
                steps.append(
                    step(
                        derivative_rule(t, x),
                        rf"\frac{{d}}{{d{tx(x)}}}\left({tx(t)}\right) = {tx(diff(t, x))}",
                    )
                )
                steps.extend(rule_details(t, x))
        else:
            steps.append(
                step(
                    f"{label_text}: {derivative_rule(current, x).lower()}",
                    rf"\frac{{d}}{{d{tx(x)}}}\left({tx(current)}\right) = {tx(nxt)}",
                )
            )
            steps.extend(rule_details(current, x))
        simplified = simplify(nxt)
        if simplified != nxt:
            steps.append(step("Simplificando", rf"{label}({tx(x)}) = {tx(simplified)}"))
        else:
            steps.append(step("Resultado parcial", rf"{label}({tx(x)}) = {tx(simplified)}"))
        current = simplified
    return current, steps


def int_arg(expr) -> str:
    return rf"\left({tx(expr)}\right)" if expr.is_Add else tx(expr)


def integral_rule(term, x: Symbol) -> str:
    coef, rest = term.as_independent(x)
    if not term.has(x):
        return "Integral de constante"
    if rest == 1 / x:
        return "Integral de 1/x (logaritmo)"
    if rest.is_Pow and rest.as_base_exp()[0] == x and not rest.as_base_exp()[1].has(x):
        return "Regra da potência"
    if rest == x:
        return "Regra da potência"
    if rest.func.__name__ in ("exp",) and rest.args[0] == x:
        return "Integral da exponencial"
    if rest.func.__name__ in ("sin", "cos") and rest.args[0] == x:
        return "Integral trigonométrica básica"
    return "Integração direta (técnica escolhida pelo SymPy)"


def real_antiderivative(F, x: Symbol):
    """Troca c·ln(u) por c·ln|u|: a derivada, c·u'/u, é a mesma e vale também para u < 0."""

    def fix(term):
        coef, rest = term.as_independent(x, as_Add=False)
        if isinstance(rest, log) and not rest.args[0].is_positive:
            return coef * log(Abs(rest.args[0]))
        return term

    return F.func(*map(fix, F.args)) if F.is_Add else fix(F)


def antiderivative(expr, x: Symbol):
    return real_antiderivative(simplify(integrate(expr, x)), x)


def _interior_singularities(expr, x: Symbol, lower, upper) -> list:
    if safe_order(lower, upper) != -1:
        return []
    try:
        points = singularities(expr, x, domain=Interval.open(lower, upper))
    except (NotImplementedError, ValueError, TypeError):
        return []
    if not isinstance(points, FiniteSet):
        return []
    return sorted((p for p in points if safe_real_number(p) is not None), key=safe_real_number)


def safe_order(left, right):
    """-1, 0 ou 1 para limites reais (ou infinitos); None se não forem comparáveis."""
    if not (left.is_extended_real and right.is_extended_real):
        return None
    if left == right:
        return 0
    return -1 if (left < right) == True else 1  # noqa: E712


def definite_value(expr, x: Symbol, lower, upper, cuts: list):
    """Valor da integral, ou None se algum trecho divergir."""
    edges = [lower, *cuts, upper]
    total = S.Zero
    for left, right in zip(edges, edges[1:]):
        part = integrate(expr, (x, left, right))
        if part.has(Integral):
            part = part.evalf(8)
            if part.has(Integral):
                raise InvalidInput("Não foi possível calcular esta integral definida.")
        if part.has(oo, -oo, zoo, nan, AccumBounds):
            return None
        total += part
    total = simplify(total)
    if total.is_extended_real is False:
        raise InvalidInput("A função não está definida nos reais em todo o intervalo de integração.")
    return total


def integral_steps(expr, x: Symbol, definite: bool, lower, upper):
    steps = [step("Integrando", rf"\int {int_arg(expr)}\,d{tx(x)}")]
    raw = integrate(expr, x)
    if raw.has(Integral):
        raise InvalidInput("Não foi possível encontrar a antiderivada desta função.")
    F = real_antiderivative(simplify(raw), x)
    if expr.is_Add and len(expr.args) <= 8:
        pieces = " + ".join(rf"\int {tx(t)}\,d{tx(x)}" for t in expr.args)
        steps.append(step("Linearidade: integra-se termo a termo", rf"\int {int_arg(expr)}\,d{tx(x)} = {pieces}"))
        for t in expr.args:
            steps.append(
                step(
                    integral_rule(t, x),
                    rf"\int {int_arg(t)}\,d{tx(x)} = {tx(antiderivative(t, x))}",
                )
            )
    else:
        steps.append(step(integral_rule(expr, x), rf"\int {int_arg(expr)}\,d{tx(x)} = {tx(F)}"))
    if not definite:
        steps.append(step("Constante de integração", rf"{tx(F)} + C"))
        return F, steps

    steps.append(step("Antiderivada F(x)", rf"F({tx(x)}) = {tx(F)}"))
    cuts = _interior_singularities(expr, x, lower, upper)
    if cuts:
        points = ", ".join(to_text(cut) for cut in cuts)
        steps.append(
            step(
                "Integral imprópria",
                note=f"O integrando não está definido em {to_text(x)} = {points}, dentro do intervalo: "
                "o Teorema Fundamental não se aplica direto e cada trecho é calculado à parte.",
            )
        )
    else:
        upper_val, lower_val = F.subs(x, upper), F.subs(x, lower)
        if not any(v.has(zoo, oo, -oo, nan, AccumBounds) for v in (upper_val, lower_val)):
            steps.append(
                step(
                    "Teorema Fundamental: F(b) − F(a)",
                    rf"\left. F \right|_{{{tx(lower)}}}^{{{tx(upper)}}} = \left({tx(simplify(upper_val))}\right) - \left({tx(simplify(lower_val))}\right)",
                )
            )
    return definite_value(expr, x, lower, upper, cuts), steps


def is_continuous_at(expr, x: Symbol, a, value) -> bool:
    try:
        return all(simplify(limit(expr, x, a, dir=side) - value) == 0 for side in ("+", "-"))
    except Exception:
        return False


def limit_problem(value) -> str:
    """Explica por que o valor não é um limite real, ou devolve texto vazio."""
    if value.has(AccumBounds):
        return "O limite não existe (a função oscila)."
    if value.has(nan, zoo) or (value not in (oo, -oo) and value.is_extended_real is False):
        return "O limite não existe nos números reais."
    return ""


def solve_roots(expr, x: Symbol) -> dict:
    solutions = solveset(Eq(expr, 0), x, domain=S.Reals)
    steps = [step("Equação", rf"{tx(expr)} = 0")]
    factored = factor(expr)
    if factored != expr:
        steps.append(step("Fatorando", rf"{tx(factored)} = 0"))
    if solutions == S.EmptySet:
        steps.append(step("Conjunto solução", r"\varnothing"))
        return ok("Não há raízes reais.", r"\text{Não há raízes reais}", steps)
    if solutions == S.Reals:
        steps.append(step("Conjunto solução", r"\mathbb{R}"))
        return ok("Todo número real é raiz.", rf"{tx(x)} \in \mathbb{{R}}", steps)

    items = describe_solutions(solutions)
    if items:
        text = "\n".join(f"{to_text(x)} = {value}" for value, _ in items)
        tex = r" \quad\text{ou}\quad ".join(f"{tx(x)} = {value}" for _, value in items)
        steps.append(step("Conjunto solução (reais)", tex))
        return ok(text, tex, steps)

    if expr.free_symbols != {x}:
        return fail("Não foi possível isolar as raízes desta equação.")
    low, high = SEARCH_WINDOW
    roots = [Float(root, 8) for root in find_roots(expr, x)]
    if not roots:
        return fail(
            f"Não há solução exata conhecida, e a busca numérica não achou raízes em [{low}, {high}]."
        )
    text = "\n".join(f"{to_text(x)} ≈ {to_text(root)}" for root in roots)
    tex = r",\quad ".join(rf"{tx(x)} \approx {tx(root)}" for root in roots)
    steps.append(
        step(
            "Aproximação numérica",
            tex,
            f"Não há forma exata. A busca cobre só [{low}, {high}] e pode não ver raízes em que "
            "o gráfico apenas toca o eixo.",
        )
    )
    return ok(text, tex, steps)


def solve_calculus(request: CalculateRequest) -> dict:
    operation = (request.operation or "").strip()
    variable_name = (request.variable or "x").strip() or "x"
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,15}", variable_name) or "__" in variable_name:
        raise InvalidInput("Nome de variável inválido.")
    x = Symbol(variable_name, real=True)
    expr = parse_math(request.expression, variable=variable_name, real=True)
    response = _solve(operation, request, expr, x)
    others = sorted(to_text(symbol) for symbol in expr.free_symbols - {x})
    if response["success"] and others and operation != "Estudo de Função":
        response["steps"].insert(
            0,
            step(
                "Atenção aos símbolos",
                note=f"Tratado como constante: {', '.join(others)}. "
                f"A variável é {variable_name}; para multiplicar, use *, como em x*y.",
            ),
        )
    return response


def _solve(operation: str, request: CalculateRequest, expr, x: Symbol) -> dict:

    if operation == "Derivada":
        order = max(1, min(request.order or 1, 5))
        result, steps = derivative_steps(expr, x, order)
        prime = "f'" if order == 1 else f"f^{{({order})}}"
        return ok(to_text(result), rf"{prime}({tx(x)}) = {tx(result)}", steps)

    if operation == "Integral":
        if request.definite_integral:
            if not request.lower_bound or not request.upper_bound:
                return fail("Limites inferior e superior são obrigatórios.")
            lower, upper = parse_point(request.lower_bound), parse_point(request.upper_bound)
            value, steps = integral_steps(expr, x, True, lower, upper)
            if value is None:
                steps.append(step("A integral diverge", note="Pelo menos um trecho não tem valor finito."))
                return ok(DIVERGES, r"\text{A integral diverge}", steps)
            tex = rf"\int_{{{tx(lower)}}}^{{{tx(upper)}}} {int_arg(expr)}\,d{tx(x)} = {tx(value)}"
            steps.append(step("Resultado", tex))
            return ok(to_text(value), tex, steps)
        F, steps = integral_steps(expr, x, False, None, None)
        return ok(f"{to_text(F)} + C", rf"\int {int_arg(expr)}\,d{tx(x)} = {tx(F)} + C", steps)

    if operation == "Limite":
        if not request.point:
            return fail("O ponto do limite é obrigatório.")
        a = parse_point(request.point)
        direction = request.direction or "+"
        steps = [step("Limite pedido", rf"\lim_{{{tx(x)} \to {tx(a)}{'^+' if direction == '+' else '^-' if direction == '-' else ''}}} {tx(expr)}")]
        if a not in (oo, -oo):
            direct = expr.subs(x, a)
            if direct.has(nan):
                steps.append(step("Substituição direta", note="Resulta em indeterminação (0/0, ∞/∞, …): é preciso calcular o limite."))
            elif direct.has(zoo):
                steps.append(step("Substituição direta", note="Resulta em divisão por zero: analise o comportamento ao redor do ponto."))
            elif direct.is_extended_real is not False:
                note = "A função é contínua neste ponto." if is_continuous_at(expr, x, a, direct) else "A função não é contínua neste ponto: o limite pode ser diferente deste valor."
                steps.append(step("Substituição direta", rf"f({tx(a)}) = {tx(simplify(direct))}", note))
        if direction == "both" and a not in (oo, -oo):
            right = simplify(limit(expr, x, a, dir="+"))
            left = simplify(limit(expr, x, a, dir="-"))
            steps.append(step("Limite lateral à direita", rf"\lim_{{{tx(x)} \to {tx(a)}^+}} f = {tx(right)}"))
            steps.append(step("Limite lateral à esquerda", rf"\lim_{{{tx(x)} \to {tx(a)}^-}} f = {tx(left)}"))
            problem = limit_problem(right) or limit_problem(left)
            if problem:
                return ok(problem, r"\text{O limite não existe}", steps)
            if right != left and simplify(right - left) != 0:
                steps.append(step("Laterais diferentes", note="O limite bilateral não existe."))
                return ok("O limite não existe (limites laterais diferentes).", r"\text{O limite não existe}", steps)
            value = right
        elif direction in ("+", "-") and a not in (oo, -oo):
            value = simplify(limit(expr, x, a, dir=direction))
        else:
            value = simplify(limit(expr, x, a))
        problem = limit_problem(value)
        if problem:
            return ok(problem, r"\text{O limite não existe}", steps)
        side = "^+" if direction == "+" else "^-" if direction == "-" else ""
        tex = rf"\lim_{{{tx(x)} \to {tx(a)}{side if a not in (oo, -oo) else ''}}} {tx(expr)} = {tx(value)}"
        steps.append(step("Resultado", tex))
        return ok(to_text(value), tex, steps)

    if operation == "Raízes":
        return solve_roots(expr, x)

    if operation == "Reta Tangente":
        if not request.point:
            return fail("Informe o ponto de tangência.")
        a = parse_math(request.point)
        fa = simplify(expr.subs(x, a))
        fp = simplify(diff(expr, x))
        slope = simplify(fp.subs(x, a))
        if any(v.has(zoo, oo, -oo, nan) or v.is_extended_real is False for v in (fa, slope)):
            return fail("A função ou a derivada não está definida neste ponto.")
        line = simplify(slope * (x - a) + fa)
        steps = [
            step("Valor da função no ponto", rf"f({tx(a)}) = {tx(fa)}"),
            step("Derivada", rf"f'({tx(x)}) = {tx(fp)}"),
            step("Coeficiente angular", rf"m = f'({tx(a)}) = {tx(slope)}"),
            step("Equação da reta", rf"y - {tx(fa)} = {tx(slope)}\left({tx(x)} - {tx(a)}\right)"),
            step("Forma reduzida", rf"y = {tx(line)}"),
        ]
        return ok(f"y = {to_text(line)}", rf"y = {tx(line)}", steps)

    if operation == "Estudo de Função":
        free_symbols = list(expr.free_symbols)
        if len(free_symbols) == 0:
            analysis = analyze_function(expr, x)
            analysis["mode_message"] = "Expressão constante no domínio real."
            return ok(to_text(expr), tx(expr), analysis=analysis)
        if len(free_symbols) > 1:
            return fail("Estudo de função suporta apenas funções reais de uma variável.")
        analysis = analyze_function(expr, free_symbols[0])
        return ok("Estudo de função concluído.", analysis=analysis)

    return fail(f"Operação de Cálculo não suportada: {operation}")
