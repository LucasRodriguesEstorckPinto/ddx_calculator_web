export function SectionLabel({ index, children }: { index: string; children: React.ReactNode }) {
  return (
    <p className="font-mono text-xs uppercase tracking-[0.18em] text-zinc-500">
      <span className="text-[#005EB8]">{index}</span>
      <span className="mx-2 text-zinc-700">—</span>
      {children}
    </p>
  );
}
