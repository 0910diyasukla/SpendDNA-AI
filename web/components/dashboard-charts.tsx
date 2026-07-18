"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

const COLORS = [
  "#6366f1",
  "#22c55e",
  "#f59e0b",
  "#ef4444",
  "#06b6d4",
  "#a855f7",
  "#ec4899",
  "#84cc16",
];

type DashboardChartsProps = {
  categoryBreakdown: { category: string; amount: number }[];
  monthlyTrends: { month: string; spend: number; income: number }[];
  incomeVsExpense: { name: string; value: number }[];
  topMerchants: { merchant: string; amount: number }[];
};

function formatInr(value: number) {
  return `₹${value.toLocaleString("en-IN")}`;
}

function tooltipInr(value: unknown) {
  const num = typeof value === "number" ? value : Number(value);
  return formatInr(Number.isFinite(num) ? num : 0);
}

export function DashboardCharts({
  categoryBreakdown,
  monthlyTrends,
  incomeVsExpense,
  topMerchants,
}: DashboardChartsProps) {
  const hasData =
    categoryBreakdown.length > 0 ||
    monthlyTrends.length > 0 ||
    incomeVsExpense.some((x) => x.value > 0);

  if (!hasData) {
    return (
      <Card>
        <CardContent className="py-8 text-sm text-muted-foreground">
          Upload a statement to populate charts.
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle>Category breakdown</CardTitle>
          <CardDescription>Where your money went</CardDescription>
        </CardHeader>
        <CardContent className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={categoryBreakdown}
                dataKey="amount"
                nameKey="category"
                cx="50%"
                cy="50%"
                outerRadius={90}
                label={({ name }) => String(name ?? "")}
              >
                {categoryBreakdown.map((_, index) => (
                  <Cell key={index} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip formatter={tooltipInr} />
            </PieChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Income vs expense</CardTitle>
          <CardDescription>Statement totals</CardDescription>
        </CardHeader>
        <CardContent className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={incomeVsExpense}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis tickFormatter={(v) => `₹${v / 1000}k`} />
              <Tooltip formatter={tooltipInr} />
              <Bar dataKey="value" fill="#6366f1" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {monthlyTrends.length > 0 ? (
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Monthly trends</CardTitle>
            <CardDescription>Spend and income over time</CardDescription>
          </CardHeader>
          <CardContent className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={monthlyTrends}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis tickFormatter={(v) => `₹${v / 1000}k`} />
                <Tooltip formatter={tooltipInr} />
                <Legend />
                <Line type="monotone" dataKey="spend" stroke="#ef4444" strokeWidth={2} />
                <Line type="monotone" dataKey="income" stroke="#22c55e" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      ) : null}

      {topMerchants.length > 0 ? (
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Top merchants</CardTitle>
          </CardHeader>
          <CardContent className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={topMerchants} layout="vertical" margin={{ left: 24 }}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" tickFormatter={(v) => `₹${v / 1000}k`} />
                <YAxis type="category" dataKey="merchant" width={100} />
                <Tooltip formatter={tooltipInr} />
                <Bar dataKey="amount" fill="#06b6d4" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      ) : null}
    </div>
  );
}
