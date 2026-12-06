"use client";

import Link from "next/link";

import { Logo } from "@/components/ui/logo";
import { REPO_URL } from "@/lib/site";

const navItems = [
  { label: "Operações", href: "#operacoes" },
  { label: "Exemplo", href: "#exemplo" },
  { label: "Sobre", href: "#sobre" },
];

export function Header() {
  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-white/[0.06] bg-[#050505]/70 backdrop-blur-md">
      <div className="container-ddx flex h-16 items-center justify-between">
        <Link href="/" aria-label="DDX, página inicial">
          <Logo className="text-2xl" />
        </Link>

        <nav className="flex items-center gap-7 text-sm">
          <div className="hidden items-center gap-7 md:flex">
            {navItems.map((item) => (
              <a key={item.href} href={item.href} className="text-zinc-400 transition-colors hover:text-white">
                {item.label}
              </a>
            ))}
            <a
              href={REPO_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="text-zinc-400 transition-colors hover:text-white"
            >
              GitHub
            </a>
          </div>

          <Link
            href="/app"
            className="rounded-md bg-[#005EB8] px-4 py-2 font-medium text-white transition-colors hover:bg-[#0a6cd0]"
          >
            Abrir calculadora
          </Link>
        </nav>
      </div>
    </header>
  );
}
