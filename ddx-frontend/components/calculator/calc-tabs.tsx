"use client";

import type { CalcMode } from "@/lib/math-api";

type CalcTabsProps = {
  value: CalcMode;
  onChange: (value: CalcMode) => void;
};

export function CalcTabs({ value, onChange }: CalcTabsProps) {
  return (
    <div role="group" aria-label="Área da matemática" className="glass inline-flex rounded-2xl p-1 overflow-x-auto">
      <button
        type="button"
        aria-pressed={value === "alglin"}
        onClick={() => onChange("alglin")}
        className={`rounded-xl px-5 py-3 text-sm font-medium transition whitespace-nowrap ${
          value === "alglin"
            ? "bg-[#005EB8] text-white" 
            : "text-zinc-300 hover:bg-white/5"
        }`}
      >
        Álgebra Linear
      </button>

      <button
        type="button"
        aria-pressed={value === "calc1"}
        onClick={() => onChange("calc1")}
        className={`rounded-xl px-5 py-3 text-sm font-medium transition whitespace-nowrap ${
          value === "calc1"
            ? "bg-[#005EB8] text-white"
            : "text-zinc-300 hover:bg-white/5"
        }`}
      >
        Cálculo 1
      </button>
    </div>
  );
}
