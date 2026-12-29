"use client";

import { BlockMath, InlineMath } from "react-katex";
import "katex/dist/katex.min.css";

import { Reveal } from "@/components/ui/reveal";
import { SectionLabel } from "@/components/ui/section-label";

const f = (x: number) => x * x * Math.sin(x);
const df = (x: number) => 2 * x * Math.sin(x) + x * x * Math.cos(x);

const PLOT = { width: 520, height: 220, xMin: -5, xMax: 5, yMin: -30, yMax: 30, samples: 160 };

function toPath(fn: (x: number) => number) {
  const { width, height, xMin, xMax, yMin, yMax, samples } = PLOT;
  const sx = (x: number) => ((x - xMin) / (xMax - xMin)) * width;
  const sy = (y: number) => height - ((y - yMin) / (yMax - yMin)) * height;

  return Array.from({ length: samples + 1 }, (_, i) => {
    const x = xMin + ((xMax - xMin) * i) / samples;
    return `${i === 0 ? "M" : "L"}${sx(x).toFixed(1)},${sy(fn(x)).toFixed(1)}`;
  }).join(" ");
}

const F_PATH = toPath(f);
const DF_PATH = toPath(df);

const steps = [
  {
    rule: "Regra do produto",
    tex: "\\frac{d}{dx}\\big[u\\,v\\big] = u'\\,v + u\\,v'",
  },
  {
    rule: "Identificar as partes",
    tex: "u = x^2,\\quad v = \\sin x \\;\\Rightarrow\\; u' = 2x,\\quad v' = \\cos x",
  },
  {
    rule: "Substituir",
    tex: "f'(x) = 2x\\sin x + x^2\\cos x",
  },
];

const outputs = [
  {
    title: "Passos",
    text: "As regras aplicadas aparecem na ordem em que foram usadas, em notação matemática.",
  },
  {
    title: "Gráfico",
    text: "A função aparece junto com a derivada ou a antiderivada calculada; dá para ajustar o intervalo e dar zoom.",
  },
  {
    title: "Explicação",
    text: "Se o passo a passo não bastar, um assistente de IA explica o resultado e o conceito por trás dele.",
  },
  {
    title: "Histórico",
    text: "Os últimos cálculos ficam salvos no navegador para você voltar a eles depois.",
  },
];

export function Example() {
  return (
    <section id="exemplo" className="scroll-mt-16 border-b border-white/[0.06] py-24 md:py-32">
      <div className="container-ddx">
        <Reveal>
          <SectionLabel index="02">Na prática</SectionLabel>
          <h2 className="mt-5 max-w-2xl text-3xl font-semibold leading-tight tracking-[-0.02em] text-white sm:text-4xl">
            Você digita a expressão. O DDX mostra como chegar lá.
          </h2>
        </Reveal>

        <div className="mt-14 grid gap-12 lg:grid-cols-12 lg:gap-10">
          <Reveal delay={0.05} className="lg:col-span-7">
            <figure className="overflow-hidden rounded-lg border border-white/10 bg-[#08080b]">
              <div className="flex items-center justify-between border-b border-white/10 px-5 py-3 font-mono text-xs text-zinc-500">
                <span>Derivada · em relação a x</span>
                <span className="text-zinc-300">x**2*sin(x)</span>
              </div>

              <ol className="divide-y divide-white/[0.06]">
                {steps.map((step, index) => (
                  <li key={step.rule} className="grid gap-1 px-5 py-4 sm:grid-cols-[9rem_1fr] sm:items-center sm:gap-4">
                    <span className="font-mono text-xs text-zinc-500">
                      <span className="text-[#4a95e0]">{index + 1}.</span> {step.rule}
                    </span>
                    <div className="overflow-x-auto text-zinc-200 [&_.katex-display]:my-0 [&_.katex-display]:text-left">
                      <BlockMath math={step.tex} />
                    </div>
                  </li>
                ))}
              </ol>

              <div className="border-t border-white/10 px-5 pb-4 pt-5">
                <svg
                  viewBox={`0 0 ${PLOT.width} ${PLOT.height}`}
                  className="h-auto w-full"
                  role="img"
                  aria-label="Gráfico de f(x) = x² sen x e da sua derivada entre -5 e 5"
                >
                  <line x1={0} x2={PLOT.width} y1={PLOT.height / 2} y2={PLOT.height / 2} stroke="rgba(255,255,255,0.12)" />
                  <line x1={PLOT.width / 2} x2={PLOT.width / 2} y1={0} y2={PLOT.height} stroke="rgba(255,255,255,0.12)" />
                  <path d={DF_PATH} fill="none" stroke="#71717a" strokeWidth={1.25} strokeDasharray="4 4" />
                  <path d={F_PATH} fill="none" stroke="#005EB8" strokeWidth={2} />
                </svg>

                <figcaption className="mt-3 flex flex-wrap gap-x-6 gap-y-1 font-mono text-xs text-zinc-500">
                  <span className="flex items-center gap-2">
                    <span className="h-0.5 w-4 bg-[#005EB8]" />
                    <InlineMath math="f(x)" />
                  </span>
                  <span className="flex items-center gap-2">
                    <span className="w-4 border-t border-dashed border-zinc-500" />
                    <InlineMath math="f'(x)" />
                  </span>
                  <span className="ml-auto">x ∈ [−5, 5]</span>
                </figcaption>
              </div>
            </figure>
          </Reveal>

          <Reveal delay={0.1} className="lg:col-span-5">
            <dl className="divide-y divide-white/[0.06] border-y border-white/[0.06]">
              {outputs.map((item) => (
                <div key={item.title} className="grid gap-1 py-5 sm:grid-cols-[7rem_1fr] sm:gap-4">
                  <dt className="text-sm font-medium text-white">{item.title}</dt>
                  <dd className="text-sm leading-6 text-zinc-400">{item.text}</dd>
                </div>
              ))}
            </dl>
          </Reveal>
        </div>
      </div>
    </section>
  );
}
