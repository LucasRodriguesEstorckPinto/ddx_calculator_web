"use client";

import { InlineMath } from "react-katex";
import "katex/dist/katex.min.css";

import { Reveal } from "@/components/ui/reveal";
import { SectionLabel } from "@/components/ui/section-label";

type Operation = { name: string; tex: string };

const groups: { title: string; operations: Operation[] }[] = [
  {
    title: "Álgebra Linear",
    operations: [
      { name: "Determinante", tex: "\\det(A)" },
      { name: "Matriz inversa", tex: "A^{-1}" },
      { name: "Escalonamento", tex: "\\operatorname{rref}(A)" },
      { name: "Sistema linear", tex: "A\\mathbf{x} = \\mathbf{b}" },
      { name: "Posto", tex: "\\operatorname{rank}(A)" },
      { name: "Núcleo", tex: "\\ker(A)" },
      { name: "Transposta", tex: "A^{T}" },
      { name: "Traço", tex: "\\operatorname{tr}(A)" },
      { name: "Decomposição LU", tex: "A = LU" },
      { name: "Autovalores e autovetores", tex: "A\\mathbf{v} = \\lambda\\mathbf{v}" },
      { name: "Diagonalização", tex: "A = PDP^{-1}" },
    ],
  },
  {
    title: "Cálculo 1",
    operations: [
      { name: "Derivada", tex: "\\dfrac{d^n f}{dx^n}" },
      { name: "Integral", tex: "\\int_a^b f(x)\\,dx" },
      { name: "Limite", tex: "\\lim_{x \\to a} f(x)" },
      { name: "Estudo de função", tex: "f'(x),\\ f''(x)" },
      { name: "Raízes", tex: "f(x) = 0" },
      { name: "Reta tangente", tex: "y = f(a) + f'(a)(x - a)" },
    ],
  },
];

export function Operations() {
  return (
    <section id="operacoes" className="scroll-mt-16 border-b border-white/[0.06] py-24 md:py-32">
      <div className="container-ddx grid gap-14 lg:grid-cols-12 lg:gap-10">
        <Reveal className="lg:col-span-4">
          <div className="lg:sticky lg:top-28">
            <SectionLabel index="01">Operações</SectionLabel>
            <h2 className="mt-5 text-3xl font-semibold leading-tight tracking-[-0.02em] text-white sm:text-4xl">
              Duas áreas,
              <br />
              dezessete operações.
            </h2>
            <p className="mt-5 max-w-sm leading-7 text-zinc-400">
              Cada uma devolve o resultado exato, calculado pelo SymPy, e o caminho que levou até
              ele quando isso ajuda a entender.
            </p>
          </div>
        </Reveal>

        <div className="grid gap-12 md:grid-cols-2 lg:col-span-8 lg:gap-10">
          {groups.map((group, groupIndex) => (
            <Reveal key={group.title} delay={groupIndex * 0.08}>
              <div className="flex items-baseline justify-between border-b border-white/15 pb-3">
                <h3 className="text-sm font-medium text-white">{group.title}</h3>
                <span className="font-mono text-xs text-zinc-600">
                  {String(group.operations.length).padStart(2, "0")}
                </span>
              </div>

              <ul>
                {group.operations.map((operation) => (
                  <li
                    key={operation.name}
                    className="group flex items-center justify-between gap-4 border-b border-white/[0.06] py-3.5 text-sm"
                  >
                    <span className="text-zinc-300 transition-colors group-hover:text-white">
                      {operation.name}
                    </span>
                    <span className="shrink-0 text-zinc-500 transition-colors group-hover:text-[#4a95e0]">
                      <InlineMath math={operation.tex} />
                    </span>
                  </li>
                ))}
              </ul>
            </Reveal>
          ))}
        </div>
      </div>
    </section>
  );
}
