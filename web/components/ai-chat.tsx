"use client";

import { useState } from "react";
import { Loader2, MessageCircle, Send } from "lucide-react";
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

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  mode?: string;
};

export function AiChat() {
  const [question, setQuestion] = useState("What did I spend the most on?");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  async function handleAsk() {
    if (!question.trim()) return;
    setLoading(true);
    const userMessage = question.trim();
    setMessages((prev) => [...prev, { role: "user", content: userMessage }]);
    setQuestion("");

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: userMessage }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error ?? "Chat failed");
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.answer, mode: data.mode },
      ]);
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Chat failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <MessageCircle className="size-5" />
          RAG chat + insights
        </CardTitle>
        <CardDescription>
          pgvector retrieval + Qwen via Ollama. Only masked transaction text is
          sent to the model.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="max-h-64 space-y-3 overflow-y-auto rounded-lg border border-border p-4">
          {messages.length === 0 ? (
            <p className="text-sm text-muted-foreground">
              Ask about your spending after uploading a statement.
            </p>
          ) : (
            messages.map((msg, i) => (
              <div
                key={i}
                className={
                  msg.role === "user"
                    ? "ml-8 rounded-lg bg-primary/10 p-3 text-sm"
                    : "mr-8 rounded-lg bg-muted p-3 text-sm"
                }
              >
                {msg.content}
                {msg.mode ? (
                  <Badge variant="outline" className="mt-2">
                    {msg.mode}
                  </Badge>
                ) : null}
              </div>
            ))
          )}
        </div>
        <div className="flex gap-2">
          <Input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask about your spending…"
            onKeyDown={(e) => {
              if (e.key === "Enter") void handleAsk();
            }}
          />
          <Button type="button" disabled={loading} onClick={() => void handleAsk()}>
            {loading ? (
              <Loader2 className="size-4 animate-spin" />
            ) : (
              <Send className="size-4" />
            )}
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
