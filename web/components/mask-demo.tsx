"use client";

import { useState } from "react";
import { Lock, Loader2 } from "lucide-react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export function MaskDemo() {
  const [description, setDescription] = useState(
    "UPI-SWIGGY 9876543210 paid from A/C 123456789012",
  );
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<{
    description_raw: string;
    description_masked: string;
    category: string;
    subcategory: string;
  } | null>(null);

  async function handleMask() {
    setLoading(true);
    try {
      const res = await fetch("/api/mask-categorize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ description, amount: -450 }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error ?? "Mask failed");
      setResult(data);
      toast.success("PII masked before any AI call");
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Mask failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Lock className="size-5" />
          Mask before AI
        </CardTitle>
        <CardDescription>
          Account numbers, UPI, PAN, cards, and phones are redacted in FastAPI
          before Ollama or embeddings run.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="mask-input">Raw transaction text</Label>
          <Input
            id="mask-input"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </div>
        <Button type="button" disabled={loading} onClick={() => void handleMask()}>
          {loading ? (
            <>
              <Loader2 className="size-4 animate-spin" />
              Masking…
            </>
          ) : (
            "Mask & categorize"
          )}
        </Button>
        {result ? (
          <div className="space-y-2 rounded-lg border border-border bg-muted/30 p-4 text-sm">
            <p>
              <span className="font-medium">Raw:</span> {result.description_raw}
            </p>
            <p>
              <span className="font-medium">Masked:</span>{" "}
              {result.description_masked}
            </p>
            <p>
              <span className="font-medium">Category:</span> {result.category} →{" "}
              {result.subcategory}
            </p>
          </div>
        ) : null}
      </CardContent>
    </Card>
  );
}
