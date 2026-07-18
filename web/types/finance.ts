export type StatementStatus =
  | "uploaded"
  | "queued"
  | "processing"
  | "parsed"
  | "failed"
  | "ready";

export type Transaction = {
  id?: string;
  date: string | null;
  description: string;
  description_masked?: string;
  amount: number;
  balance: number | null;
  txn_type?: "debit" | "credit" | "unknown";
  category?: string;
  subcategory?: string;
  categorization_method?: string;
  is_anomaly?: boolean;
  anomaly_reasons?: string[];
};

export type HealthScore = {
  score: number;
  label: string;
  components: Record<string, number>;
};

export type Insight = {
  insight_type: string;
  title: string;
  body: string;
  severity: "info" | "warning" | "critical" | "positive";
};
