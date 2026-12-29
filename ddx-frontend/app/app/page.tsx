import type { Metadata } from "next";

import { CalculatorShell } from "@/components/calculator/calculator-shell";

export const metadata: Metadata = {
  title: "Calculadora | DDX",
};

export default function AppPage() {
  return <CalculatorShell />;
}
