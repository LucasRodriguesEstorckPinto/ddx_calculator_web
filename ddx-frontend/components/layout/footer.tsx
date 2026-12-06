import { Logo } from "@/components/ui/logo";
import { PORTFOLIO_URL, REPO_URL } from "@/lib/site";

export function Footer() {
  return (
    <footer className="border-t border-white/[0.06]">
      <div className="container-ddx flex flex-col gap-4 py-8 text-sm text-zinc-500 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <Logo className="text-base" />
          <span className="text-zinc-700">·</span>
          <span>© 2026</span>
        </div>

        <div className="flex gap-6">
          <a href={REPO_URL} target="_blank" rel="noopener noreferrer" className="transition-colors hover:text-white">
            GitHub
          </a>
          <a href={PORTFOLIO_URL} target="_blank" rel="noopener noreferrer" className="transition-colors hover:text-white">
            Portfólio
          </a>
        </div>
      </div>
    </footer>
  );
}
