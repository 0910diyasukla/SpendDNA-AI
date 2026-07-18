"use client";

import { useRef, useState } from "react";
import { FileUp, Loader2 } from "lucide-react";
import { toast } from "sonner";

import { Badge } from "@/components/ui/badge";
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
import type { Transaction } from "@/types/finance";

type UploadResponse = {
  ok: boolean;
  error?: string;
  file_name?: string;
  bytes?: number;
  transaction_count?: number;
  transactions?: Transaction[];
};

function formatAmount(amount: number) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(amount);
}

export function PdfUpload({ onUploaded }: { onUploaded?: () => void }) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<UploadResponse | null>(null);

  async function handleUpload() {
    if (!file) {
      toast.error("Choose a PDF bank statement first");
      inputRef.current?.click();
      return;
    }

    setUploading(true);
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("/api/uploads", {
        method: "POST",
        body: formData,
      });
      const data = (await res.json()) as UploadResponse & { error?: string };

      if (!res.ok) {
        throw new Error(data.error ?? `Upload failed (${res.status})`);
      }

      setResult(data);
      onUploaded?.();
      toast.success(
        `Parsed ${data.transaction_count ?? 0} transaction(s) from ${data.file_name}`,
      );
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Upload failed";
      toast.error(message);
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <FileUp className="size-5" />
            Upload bank statement
          </CardTitle>
          <CardDescription>
            PDF only, up to 20MB. Each upload replaces previous statement data.
            Transactions are parsed, masked, and categorized locally.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="pdf-upload">Statement PDF</Label>
            <Input
              id="pdf-upload"
              ref={inputRef}
              type="file"
              accept="application/pdf,.pdf"
              disabled={uploading}
              onChange={(event) => {
                const selected = event.target.files?.[0] ?? null;
                setFile(selected);
                setResult(null);
              }}
            />
            {file ? (
              <p className="text-sm text-muted-foreground">
                Selected: {file.name} ({(file.size / 1024).toFixed(1)} KB)
              </p>
            ) : null}
          </div>

          <Button
            type="button"
            disabled={uploading}
            onClick={() => void handleUpload()}
          >
            {uploading ? (
              <>
                <Loader2 className="size-4 animate-spin" />
                Uploading…
              </>
            ) : (
              <>
                <FileUp className="size-4" />
                Upload &amp; parse
              </>
            )}
          </Button>
        </CardContent>
      </Card>

      {result?.transactions && result.transactions.length > 0 ? (
        <Card>
          <CardHeader>
            <CardTitle>Extracted transactions</CardTitle>
            <CardDescription>
              Showing up to 100 rows from {result.file_name}
            </CardDescription>
          </CardHeader>
          <CardContent className="overflow-x-auto">
            <table className="w-full min-w-[640px] text-left text-sm">
              <thead>
                <tr className="border-b border-border text-muted-foreground">
                  <th className="py-2 pr-4 font-medium">Date</th>
                  <th className="py-2 pr-4 font-medium">Description</th>
                  <th className="py-2 pr-4 font-medium">Category</th>
                  <th className="py-2 pr-4 font-medium text-right">Amount</th>
                </tr>
              </thead>
              <tbody>
                {result.transactions.map((txn, index) => (
                  <tr key={`${txn.date}-${txn.description}-${index}`} className="border-b border-border/60">
                    <td className="py-2 pr-4 whitespace-nowrap">{txn.date ?? "—"}</td>
                    <td className="py-2 pr-4">{txn.description_masked ?? txn.description}</td>
                    <td className="py-2 pr-4">
                      <Badge variant="secondary">
                        {txn.category ?? "Uncategorized"}
                      </Badge>
                    </td>
                    <td className="py-2 pr-4 text-right whitespace-nowrap">
                      {formatAmount(txn.amount)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </CardContent>
        </Card>
      ) : result?.ok && result.transaction_count === 0 ? (
        <Card>
          <CardContent className="py-6 text-sm text-muted-foreground">
            Upload succeeded but no transactions were detected. The PDF parser may
            not match this bank&apos;s statement format yet.
          </CardContent>
        </Card>
      ) : null}
    </div>
  );
}
