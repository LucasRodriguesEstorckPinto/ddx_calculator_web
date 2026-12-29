import { NextResponse } from "next/server";

const GROQ_URL = "https://api.groq.com/openai/v1/chat/completions";
const MODEL = "openai/gpt-oss-20b";
const REQUEST_TIMEOUT_MS = 30_000;

const MAX_BODY_LENGTH = 40_000;
const MAX_PROMPT_LENGTH = 1_000;
const MAX_EXPRESSION_LENGTH = 4_000;
const MAX_OPERATION_LENGTH = 64;
const MAX_RESULT_LENGTH = 8_000;

const SYSTEM_PROMPT = `Você é o assistente de IA do DDX, um ambiente interativo de matemática para Álgebra Linear e Cálculo 1.
Seu objetivo é explicar conceitos, passo a passo e resultados matemáticos de forma didática e clara para estudantes de engenharia.
Use formatação LaTeX para todas as expressões matemáticas (ex: $x^2$ para inline e $$x^2$$ para blocos).`;

function fail(error: string, status: number) {
  return NextResponse.json({ error }, { status });
}

function isText(value: unknown, maxLength: number): value is string {
  return (
    typeof value === "string" &&
    value.trim().length > 0 &&
    value.length <= maxLength
  );
}

function readObject(raw: string): Record<string, unknown> | null {
  try {
    const data: unknown = JSON.parse(raw);
    return data && typeof data === "object" ? (data as Record<string, unknown>) : null;
  } catch {
    return null;
  }
}

export async function POST(req: Request) {
  const apiKey = process.env.GROQ_API_KEY?.trim();
  if (!apiKey) return fail("O assistente de IA não está configurado.", 503);

  const raw = await req.text();
  if (raw.length > MAX_BODY_LENGTH) {
    return fail("O pedido é grande demais para o assistente.", 413);
  }

  const body = readObject(raw);
  if (
    !body ||
    !isText(body.prompt, MAX_PROMPT_LENGTH) ||
    !isText(body.expression, MAX_EXPRESSION_LENGTH) ||
    !isText(body.operation, MAX_OPERATION_LENGTH)
  ) {
    return fail(
      `Pedido inválido. Escreva uma pergunta de até ${MAX_PROMPT_LENGTH} caracteres.`,
      400
    );
  }

  const result = (JSON.stringify(body.result) ?? "").slice(0, MAX_RESULT_LENGTH);
  const userMessage = `Operação selecionada: ${body.operation}
Expressão de entrada: ${body.expression}
Resultado calculado pelo backend (JSON): ${result}

Pergunta do usuário: ${body.prompt}`;

  try {
    const response = await fetch(GROQ_URL, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        model: MODEL,
        messages: [
          { role: "system", content: SYSTEM_PROMPT },
          { role: "user", content: userMessage },
        ],
        temperature: 0.2,
      }),
      signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS),
    });

    if (response.status === 429) {
      return fail("O assistente está com muitos pedidos. Tente em instantes.", 429);
    }
    if (!response.ok) throw new Error(`Groq respondeu ${response.status}`);

    const completion = (await response.json()) as {
      choices?: { message?: { content?: string } }[];
    };
    return NextResponse.json({
      text: completion.choices?.[0]?.message?.content || "Sem resposta da IA.",
    });
  } catch (error) {
    console.error("Erro no Groq:", error);
    return fail("Falha ao consultar o assistente de IA.", 502);
  }
}
