"use client";

import { useRef } from "react";
import Link from "next/link";
import { ArrowRight, ArrowUpRight } from "lucide-react";
import { InlineMath } from "react-katex";
import "katex/dist/katex.min.css";

import { SurfaceScene } from "@/components/three/surface-scene";
import { Reveal } from "@/components/ui/reveal";
import { SectionLabel } from "@/components/ui/section-label";
import { PORTFOLIO_URL, REPO_URL } from "@/lib/site";

const stack = [
  { layer: "Cálculo", tools: "Python, SymPy, NumPy" },
  { layer: "API", tools: "FastAPI, workers isolados" },
  { layer: "Interface", tools: "Next.js, Plotly, KaTeX, three.js" },
];

export function About() {
  const sectionRef = useRef<HTMLElement>(null);

  return (
    <section ref={sectionRef} id="sobre" className="scroll-mt-16 py-24 md:py-32">
      <div className="container-ddx grid items-center gap-12 lg:grid-cols-12 lg:gap-10">
        <div className="lg:col-span-6">
          <Reveal>
            <SectionLabel index="03">Sobre</SectionLabel>
            <h2 className="mt-5 max-w-lg text-3xl font-semibold leading-tight tracking-[-0.02em] text-white sm:text-4xl">
              Começou como um projeto da faculdade.
            </h2>
            <div className="mt-6 max-w-lg space-y-4 leading-7 text-zinc-400">
              <p>
                O DDX nasceu durante a graduação em Engenharia da Computação, da vontade de ter uma
                ferramenta que mostrasse o caminho até a resposta, e não só o número final.
              </p>
              <p>
                O código é aberto. Se encontrar um resultado errado ou sentir falta de alguma
                operação, abra uma issue no repositório.
              </p>
            </div>
          </Reveal>

          <Reveal delay={0.06}>
            <dl className="mt-10 max-w-lg border-t border-white/[0.06] font-mono text-xs">
              {stack.map((item) => (
                <div key={item.layer} className="flex justify-between gap-6 border-b border-white/[0.06] py-3">
                  <dt className="text-zinc-500">{item.layer}</dt>
                  <dd className="text-right text-zinc-300">{item.tools}</dd>
                </div>
              ))}
            </dl>
          </Reveal>

          <Reveal delay={0.1}>
            <div className="mt-10 flex flex-wrap items-center gap-x-8 gap-y-4">
              <Link
                href="/app"
                className="group inline-flex items-center gap-2 rounded-md bg-[#005EB8] px-5 py-3 text-sm font-medium text-white transition-colors hover:bg-[#0a6cd0]"
              >
                Abrir a calculadora
                <ArrowRight size={16} className="transition-transform group-hover:translate-x-0.5" />
              </Link>
              <a
                href={REPO_URL}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 text-sm text-zinc-400 transition-colors hover:text-white"
              >
                Repositório
                <ArrowUpRight size={15} />
              </a>
              <a
                href={PORTFOLIO_URL}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 text-sm text-zinc-400 transition-colors hover:text-white"
              >
                Outros projetos
                <ArrowUpRight size={15} />
              </a>
            </div>
          </Reveal>
        </div>

        <Reveal delay={0.08} className="lg:col-span-6">
          <figure>
            <div className="aspect-square w-full max-w-[560px] lg:ml-auto">
              <SurfaceScene variant="saddle" eventSource={sectionRef} />
            </div>
            <figcaption className="mt-2 font-mono text-xs text-zinc-500 lg:text-right">
              <span className="text-zinc-600">fig. 2</span>
              <span className="mx-3 text-zinc-700">—</span>
              <InlineMath math="z = \tfrac{1}{8}\,(x^2 - y^2)" />
            </figcaption>
          </figure>
        </Reveal>
      </div>
    </section>
  );
}
