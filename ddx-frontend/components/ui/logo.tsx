import { cn } from "@/lib/utils";

export function Logo({ className }: { className?: string }) {
  return (
    <span className={cn("font-[family-name:var(--font-space)] font-bold tracking-tight text-white", className)}>
      D<span className="text-[#005EB8]">D</span>X
    </span>
  );
}
