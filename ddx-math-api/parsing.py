import json
import re
from functools import partial
from keyword import iskeyword
from typing import Any, Optional

import sympy
from sympy import (
    E,
    Expr,
    Float,
    Function,
    I,
    Integer,
    Matrix,
    Rational,
    S,
    Symbol,
    oo,
    pi,
)
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication,
    parse_expr,
    standard_transformations,
)


class InvalidInput(Exception):
    pass


_ALLOWED_CHARS = re.compile(r"^[0-9A-Za-z_+\-*/^().,\s]*$")
_TRANSFORMS = standard_transformations + (convert_xor, implicit_multiplication)
_TOKENS = re.compile(
    r"(?P<number>(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)"
    r"|(?P<name>[A-Za-z_]\w*)(?P<call>\s*\()?"
    r"|(?P<dot>\.)"
)

_FUNCTION_NAMES = (
    "sin cos tan cot sec csc asin acos atan acot asec acsc "
    "sinh cosh tanh coth sech csch asinh acosh atanh "
    "exp log ln sqrt cbrt root Abs sign floor ceiling factorial gamma erf Max Min"
).split()

FUNCTIONS = {name: getattr(sympy, name) for name in _FUNCTION_NAMES} | {
    "abs": sympy.Abs,
    "max": sympy.Max,
    "min": sympy.Min,
    "sen": sympy.sin,
    "tg": sympy.tan,
    "cotg": sympy.cot,
    "cossec": sympy.csc,
    "senh": sympy.sinh,
    "tgh": sympy.tanh,
    "arcsen": sympy.asin,
    "arcsin": sympy.asin,
    "arccos": sympy.acos,
    "arctg": sympy.atan,
    "arctan": sympy.atan,
    "raiz": sympy.sqrt,
}
CONSTANTS = {"pi": pi, "e": E, "E": E, "I": I, "oo": oo}


def _check_names(raw: str, variable: Optional[str]) -> None:
    for token in _TOKENS.finditer(raw):
        if token["dot"]:
            raise InvalidInput("Use o ponto apenas em números decimais, como 2.5.")
        name = token["name"]
        if not name:
            continue
        if iskeyword(name):
            raise InvalidInput(f"Nome não permitido na expressão: {name}.")
        if token["call"]:
            if name not in FUNCTIONS and name not in CONSTANTS and name != variable:
                raise InvalidInput(
                    f"Função desconhecida: {name}. Para multiplicar, use *, como em {name}*(x + 1)."
                )
        elif name in FUNCTIONS and name != variable:
            raise InvalidInput(f"A função {name} precisa de parênteses, como em {name}(x).")


def parse_math(text: Any, variable: Optional[str] = None, real: bool = False):
    """Lê uma expressão digitada pelo usuário.

    parse_expr usa eval, então só os nomes liberados aqui ficam ao alcance da
    expressão: sem builtins do Python e sem acesso a atributos.
    """
    raw = str(text if text is not None else "").strip().replace("∞", "oo")
    if not raw:
        raise InvalidInput("Há um campo vazio. Preencha a expressão antes de calcular.")
    if len(raw) > 300 or "__" in raw or not _ALLOWED_CHARS.match(raw):
        raise InvalidInput("A expressão contém caracteres não permitidos.")
    _check_names(raw, variable)

    make_symbol = partial(Symbol, real=True) if real else Symbol
    names = {
        "__builtins__": {},
        "Symbol": make_symbol,
        "Function": Function,
        "Integer": Integer,
        "Float": Float,
        "Rational": Rational,
        **FUNCTIONS,
        **CONSTANTS,
    }
    local_names = {variable: make_symbol(variable)} if variable else {}
    try:
        expr = parse_expr(
            raw, local_dict=local_names, transformations=_TRANSFORMS, global_dict=names
        )
    except Exception as exc:
        raise InvalidInput("Não foi possível interpretar a expressão matemática.") from exc
    if not isinstance(expr, Expr):
        raise InvalidInput("Não foi possível interpretar a expressão matemática.")
    return expr


def parse_point(text: Optional[str]):
    raw = (text or "").strip().lower()
    if raw in ("inf", "+inf", "infinity", "+infinity", "+oo"):
        return oo
    if raw in ("-inf", "-infinity"):
        return -oo
    return parse_math(text)


def parse_matrix(raw: str) -> Matrix:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise InvalidInput("Formato de matriz inválido. Preencha a grade corretamente.")
    if not isinstance(data, list) or not data or not all(isinstance(r, list) and r for r in data):
        raise InvalidInput("Formato de matriz inválido. Preencha a grade corretamente.")
    width = len(data[0])
    if any(len(r) != width for r in data):
        raise InvalidInput("Todas as linhas da matriz precisam ter o mesmo tamanho.")
    if len(data) > 8 or width > 8:
        raise InvalidInput("Tamanho máximo suportado: 8 x 8.")
    rows = []
    for row in data:
        rows.append([S.Zero if not str(c).strip() else parse_math(c) for c in row])
    return Matrix(rows)
