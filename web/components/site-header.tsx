import Link from "next/link";
import { Dna } from "lucide-react";

import { Badge } from "@/components/ui/badge";

export function SiteHeader() {
  return (
    <header className="flex items-center justify-between border-b border-border px-6 py-4">
      <Link
        href="/"
        className="flex items-center gap-2 font-semibold tracking-tight"
      >
        <Dna className="size-5" />
        SpendDNA AI
      </Link>
      <nav className="flex items-center gap-3">
        <Badge variant="secondary">Phase 1</Badge>
        <Link
          href="/dashboard"
          className="rounded-lg bg-primary px-3 py-1.5 text-sm font-medium text-primary-foreground"
        >
          Dashboard
        </Link>
      </nav>
    </header>
  );
}
