"use client";

import { Fragment, useMemo, useState } from "react";
import { InlineMath } from "react-katex";
import "katex/dist/katex.min.css";

import { MathTex } from "@/components/calculator/math-tex";
import { toParagraphs } from "@/lib/rich-text";

type AiPanelProps = {
  expression: string;
  selectedOperation: string;
  result?: unknown;
};

function LatexRichText({ text }: { text: string }) {
  const paragraphs = useMemo(() => toParagraphs(text), [text]);

  return (
    <div className="space-y-4 text-sm leading-7 text-white/85">
      {paragraphs.map((paragraph, idx) =>
        paragraph[0].type === "block" ? (
          <div
            key={idx}
            className="rounded-xl border border-white/5 bg-white/[0.02] px-3 py-2"
          >
            <MathTex tex={paragraph[0].value} />
          </div>
        ) : (
          <p key={idx} className="whitespace-pre-wrap break-words">
            {paragraph.map((part, partIdx) =>
              part.type === "inline" ? (
                <InlineMath
                  key={partIdx}
                  math={part.value}
                  renderError={() => <code>{part.value}</code>}
                />
              ) : (
                <Fragment key={partIdx}>{part.value}</Fragment>
              )
            )}
          </p>
        )
      )}
    </div>
  );
}

export function AiPanel({
  expression,
  selectedOperation,
  result,
}: AiPanelProps) {
  const [prompt, setPrompt] = useState(
    "Explique o resultado e o conceito envolvido."
  );
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleAskAI() {
    if (!expression.trim()) {
      setError("Digite uma expressão antes de consultar o assistente.");
      return;
    }

    setLoading(true);
    setError("");
    setAnswer("");

    try {
      const response = await fetch("/api/groq", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          prompt,
          expression,
          operation: selectedOperation,
          result,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data?.error || "Falha ao consultar a IA.");
      }

      setAnswer(data.text || "Sem resposta.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Erro inesperado.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="rounded-3xl border border-white/10 bg-white/[0.03] p-5 backdrop-blur-xl">
      <div className="mb-4">
        <p className="mb-1 text-xs font-semibold uppercase tracking-[0.22em] text-[#4a95e0]">
          Assistente IA
        </p>
        <h2 className="text-xl font-semibold text-white">Groq no DDX</h2>
        <p className="mt-2 text-sm text-white/60">
          Use a IA de ultrabaixa latência para interpretar resultados, explicar conceitos e
          contextualizar a operação selecionada.
        </p>
      </div>

      <div className="space-y-3">
        <textarea
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          rows={4}
          maxLength={1000}
          aria-label="Pergunta para a IA"
          className="w-full rounded-2xl border border-white/10 bg-black/30 px-4 py-3 text-sm text-white outline-none transition focus:border-[#005EB8]/50"
          placeholder="Ex.: Explique o resultado de forma intuitiva."
        />

        <button
          type="button"
          onClick={handleAskAI}
          disabled={loading}
          className="inline-flex min-h-11 items-center justify-center rounded-2xl bg-[#005EB8] px-4 py-2 text-sm font-semibold text-white transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {loading ? "Consultando..." : "Perguntar à IA"}
        </button>

        {error ? (
          <div role="alert" className="rounded-2xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-200">
            {error}
          </div>
        ) : null}

        {answer ? (
          <div aria-live="polite" className="rounded-2xl border border-white/10 bg-black/20 p-4">
            <LatexRichText text={answer} />
          </div>
        ) : null}
      </div>
    </section>
  );
}
