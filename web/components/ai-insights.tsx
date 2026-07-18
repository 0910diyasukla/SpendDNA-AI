"use client";

import { useEffect, useState } from "react";
import { Loader2, Sparkles } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import type { HealthScore, Insight } from "@/types/finance";

const severityVariant = {
  info: "secondary",
  warning: "outline",
  critical: "destructive",
  positive: "default",
} as const;

export function AiInsights({ refreshKey }: { refreshKey: number }) {
  const [loading, setLoading] = useState(true);
  const [insights, setInsights] = useState<Insight[]>([]);
  const [health, setHealth] = useState<HealthScore | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      setLoading(true);
      try {
        const res = await fetch("/api/insights");
        const data = await res.json();
        if (!cancelled && res.ok) {
          setInsights(data.insights ?? []);
          setHealth(data.health ?? null);
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, [refreshKey]);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Sparkles className="size-5" />
          AI insights
        </CardTitle>
        <CardDescription>
          Rule-based analytics plus optional Qwen narratives via Ollama.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {loading ? (
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <Loader2 className="size-4 animate-spin" />
            Generating insights…
          </div>
        ) : (
          <>
            {health ? (
              <div className="rounded-lg border border-border p-4">
                <p className="text-sm text-muted-foreground">Financial health score</p>
                <p className="text-2xl font-semibold">
                  {health.score} / 100 — {health.label}
                </p>
              </div>
            ) : null}
            <div className="space-y-3">
              {insights.map((insight, index) => (
                <div
                  key={`${insight.insight_type}-${index}`}
                  className="rounded-lg border border-border p-4"
                >
                  <div className="mb-1 flex items-center gap-2">
                    <p className="font-medium">{insight.title}</p>
                    <Badge variant={severityVariant[insight.severity]}>
                      {insight.severity}
                    </Badge>
                  </div>
                  <p className="text-sm text-muted-foreground">{insight.body}</p>
                </div>
              ))}
            </div>
          </>
        )}
      </CardContent>
    </Card>
  );
}
