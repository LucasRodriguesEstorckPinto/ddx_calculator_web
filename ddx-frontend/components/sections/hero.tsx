"use client";

import { useRef } from "react";
import Link from "next/link";
import { ArrowRight, ArrowUpRight } from "lucide-react";
import { InlineMath } from "react-katex";
import "katex/dist/katex.min.css";

import { REPO_URL } from "@/lib/site";
import { SurfaceScene } from "@/components/three/surface-scene";

export function Hero() {
  const sectionRef = useRef<HTMLElement>(null);

  return (
    <section
      ref={sectionRef}
      className="relative flex min-h-[100svh] flex-col overflow-hidden border-b border-white/[0.06]"
    >
      <div className="absolute inset-x-0 bottom-0 h-[78%] md:h-[85%]">
        <SurfaceScene variant="ripple" eventSource={sectionRef} />
      </div>

      <div className="container-ddx relative z-10 flex-1 pt-36 md:pt-44">
        <p className="font-mono text-xs uppercase tracking-[0.18em] text-zinc-500">
          Cálculo 1 <span className="text-zinc-700">/</span> Álgebra Linear
        </p>

        <h1 className="mt-6 max-w-4xl text-5xl font-semibold leading-[1.02] tracking-[-0.03em] text-white sm:text-6xl lg:text-[5.5rem]">
          A conta inteira,
          <br />
          <span className="text-zinc-500">não só a resposta.</span>
        </h1>

        <p className="mt-8 max-w-xl text-base leading-7 text-zinc-400 sm:text-lg sm:leading-8">
          O DDX resolve derivadas, integrais, limites e operações com matrizes de forma
          simbólica, mostra cada passo até o resultado e desenha o gráfico da função.
        </p>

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
            Código no GitHub
            <ArrowUpRight size={15} />
          </a>
        </div>
      </div>

      <div className="container-ddx relative z-10 flex items-end justify-between gap-6 pb-8 pt-24 font-mono text-xs text-zinc-500">
        <p>
          <span className="text-zinc-600">fig. 1</span>
          <span className="mx-3 text-zinc-700">—</span>
          <InlineMath math="z = 1{,}2\,\sin(0{,}4\,r - 1{,}5\,t),\quad r = \sqrt{x^2 + y^2}" />
        </p>
        <p className="hidden sm:block">SymPy · FastAPI · Next.js</p>
      </div>
    </section>
  );
}
