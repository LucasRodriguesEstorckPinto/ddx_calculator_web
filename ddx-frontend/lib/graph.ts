import {
  compile,
  derivative,
  evaluate,
  parse,
  type EvalFunction,
  type SymbolNode,
} from "mathjs";

export type ParsedPoint = { x: number; y: number };

export type FunctionSeries = {
  x: number[];
  y: Array<number | null>;
  parseError: string | null;
};

export type TangentData = ParsedPoint & {
  slope: number;
  lineX: [number, number];
  lineY: [number, number];
};

export const DEFAULT_INTERVAL: [number, number] = [-10, 10];

const SAMPLES = 480;
const MAX_ABS_Y = 1e6;

// Nomes aceitos pela API que o mathjs conhece por outro nome.
const MATHJS_NAMES: Record<string, string> = {
  ln: "log",
  sen: "sin",
  tg: "tan",
  cotg: "cot",
  cossec: "csc",
  senh: "sinh",
  tgh: "tanh",
  arcsen: "asin",
  arcsin: "asin",
  arccos: "acos",
  arctg: "atan",
  arctan: "atan",
  raiz: "sqrt",
  Abs: "abs",
  ceiling: "ceil",
  root: "nthRoot",
  Max: "max",
  Min: "min",
  E: "e",
  oo: "Infinity",
};

export function parseInterval(interval: string): [number, number] {
  const [a, b] = interval
    .replace(/[[\]]/g, "")
    .split(",")
    .map((value) => (value.trim() ? Number(value) : NaN));

  return Number.isFinite(a) && Number.isFinite(b) && a < b
    ? [a, b]
    : DEFAULT_INTERVAL;
}

export function toMathJs(expression: string) {
  return expression
    .trim()
    .replace(/\*\*/g, "^")
    .replace(/∞/g, "Infinity")
    .replace(/[A-Za-z_]\w*/g, (name) => MATHJS_NAMES[name] ?? name);
}

function isIncomplete(expression: string) {
  if (!expression || /[+\-*/^,(]$/.test(expression)) return true;

  let balance = 0;
  for (const char of expression) {
    if (char === "(") balance += 1;
    if (char === ")") balance -= 1;
    if (balance < 0) return true;
  }
  return balance !== 0;
}

const CONSTANTS = new Set(["e", "pi", "Infinity"]);

/** O mathjs trata letras como t e m como unidades de medida, então elas não dão erro. */
function findUnknownSymbol(source: string, variable: string) {
  const unknown = parse(source).filter((node, _path, parent) => {
    if (node.type !== "SymbolNode") return false;
    const { name } = node as SymbolNode;
    const isFunctionName =
      parent?.type === "FunctionNode" && (parent as { fn?: unknown }).fn === node;
    return !isFunctionName && name !== variable && !CONSTANTS.has(name);
  });
  return (unknown[0] as SymbolNode | undefined)?.name;
}

function emptySeries(parseError: string): FunctionSeries {
  return { x: [], y: [], parseError };
}

export function buildSeries(
  expression: string,
  variable: string,
  [minX, maxX]: [number, number]
): FunctionSeries {
  const source = toMathJs(expression);
  if (isIncomplete(source)) {
    return emptySeries("Expressão incompleta. Termine de digitar para visualizar.");
  }

  let compiled: EvalFunction;
  try {
    compiled = compile(source);
    const unknown = findUnknownSymbol(source, variable);
    if (unknown) {
      return emptySeries(
        `O gráfico não reconhece "${unknown}". A variável escolhida é ${variable}.`
      );
    }
  } catch {
    return emptySeries("Não foi possível interpretar a expressão.");
  }

  const x: number[] = [];
  const y: Array<number | null> = [];

  for (let i = 0; i <= SAMPLES; i++) {
    const value = minX + ((maxX - minX) * i) / SAMPLES;
    let result: unknown = null;
    try {
      result = compiled.evaluate({ [variable]: value });
    } catch {
      // Função desconhecida ou ponto fora do domínio: fica sem valor.
    }
    x.push(value);
    y.push(
      typeof result === "number" && Math.abs(result) < MAX_ABS_Y ? result : null
    );
  }

  if (y.every((value) => value === null)) {
    return emptySeries("A função não tem valores reais neste intervalo.");
  }

  return { x, y, parseError: null };
}

export function parsePoint(point: string): ParsedPoint | null {
  const match = /^\(([^,]+),(.+)\)$/.exec(point.trim());
  if (!match) return null;

  try {
    const x = Number(evaluate(toMathJs(match[1])));
    const y = Number(evaluate(toMathJs(match[2])));
    return Number.isFinite(x) && Number.isFinite(y) ? { x, y } : null;
  } catch {
    return null;
  }
}

export function buildTangent(
  expression: string,
  variable: string,
  tangentPoint: string,
  [minX, maxX]: [number, number]
): TangentData | null {
  try {
    const source = toMathJs(expression);
    const x = Number(evaluate(toMathJs(tangentPoint)));
    const y = Number(compile(source).evaluate({ [variable]: x }));
    const slope = Number(derivative(source, variable).evaluate({ [variable]: x }));
    if (![x, y, slope].every(Number.isFinite)) return null;

    return {
      x,
      y,
      slope,
      lineX: [minX, maxX],
      lineY: [slope * (minX - x) + y, slope * (maxX - x) + y],
    };
  } catch {
    return null;
  }
}

export function getYRange(
  values: Array<number | null>
): [number, number] | undefined {
  const valid = values.filter((value): value is number => value !== null);
  if (valid.length === 0) return undefined;

  const min = Math.min(...valid);
  const max = Math.max(...valid);
  const padding = min === max ? 1 : (max - min) * 0.12;
  return [min - padding, max + padding];
}
