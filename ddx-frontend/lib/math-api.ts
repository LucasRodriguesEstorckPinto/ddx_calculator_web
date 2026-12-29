export type CalcMode = "alglin" | "calc1";

export type CalculatePayload = {
  mode: CalcMode;
  expression: string;
  operation: string;
  variable?: string;
  point?: string;
  direction?: string;
  order?: number;
  definite_integral?: boolean;
  lower_bound?: string;
  upper_bound?: string;
};

export type CalcStep = {
  title: string;
  latex: string;
  note: string;
};

export type AnalysisResult = {
  mode_message?: string;
  domain?: string;
  domain_intervals?: string[];
  first_derivative?: string;
  second_derivative?: string;
  critical_points?: string[];
  stationary_points?: string[];
  inflection_candidates?: string[];
  singularities?: string[];
  removable_discontinuities?: string[];
  increasing_intervals?: string[];
  decreasing_intervals?: string[];
  concave_up_intervals?: string[];
  concave_down_intervals?: string[];
  local_maxima?: string[];
  local_minima?: string[];
  vertical_asymptotes?: string[];
} | null;

export type CalculateResponse = {
  success: boolean;
  result: string;
  latex: string;
  steps: CalcStep[];
  error: string;
  analysis: AnalysisResult;
};

// Cobre a espera na fila da API (até 2 rodadas de 8 s) mais o próprio cálculo.
export const REQUEST_TIMEOUT_MS = 30_000;

const API_BASE =
  process.env.NEXT_PUBLIC_MATH_API_URL?.trim() || "http://127.0.0.1:8000";

function parseResponse(text: string): CalculateResponse {
  try {
    const data = JSON.parse(text) as Partial<CalculateResponse>;
    return {
      success: Boolean(data.success),
      result: data.result ?? "",
      latex: data.latex ?? "",
      steps: data.steps ?? [],
      error: data.error ?? "",
      analysis: data.analysis ?? null,
    };
  } catch {
    throw new Error(`INVALID_JSON: ${text.slice(0, 300)}`);
  }
}

export async function calculateMath(
  payload: CalculatePayload,
  signal?: AbortSignal
): Promise<CalculateResponse> {
  const controller = new AbortController();
  const cancel = () => controller.abort(new Error("ABORTED"));
  const timer = setTimeout(
    () => controller.abort(new Error("TIMEOUT")),
    REQUEST_TIMEOUT_MS
  );
  if (signal?.aborted) cancel();
  signal?.addEventListener("abort", cancel);

  try {
    const response = await fetch(`${API_BASE}/calculate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      signal: controller.signal,
    });
    const text = await response.text();

    if (!response.ok) {
      throw new Error(`HTTP_${response.status}: ${text.slice(0, 300)}`);
    }
    return parseResponse(text);
  } catch (error) {
    throw controller.signal.aborted ? controller.signal.reason : error;
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener("abort", cancel);
  }
}
