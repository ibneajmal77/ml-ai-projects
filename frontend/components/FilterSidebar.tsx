"use client";

import { Agent, TicketFilters } from "@/types";

const STATUSES = ["open", "in_progress", "resolved", "closed"];
const PRIORITIES = ["low", "medium", "high", "critical"];
const SENTIMENTS = ["positive", "neutral", "negative", "angry"];

function FilterGroup({
  label,
  options,
  value,
  onChange,
}: {
  label: string;
  options: { value: string; label: string }[];
  value: string | undefined;
  onChange: (v: string | undefined) => void;
}) {
  return (
    <div className="mb-6">
      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">{label}</p>
      <div className="flex flex-col gap-1">
        {options.map((opt) => (
          <button
            key={opt.value}
            onClick={() => onChange(value === opt.value ? undefined : opt.value)}
            className={`text-left text-sm px-3 py-1.5 rounded-md transition-colors ${
              value === opt.value
                ? "bg-blue-100 text-blue-700 font-medium"
                : "text-gray-600 hover:bg-gray-100"
            }`}
          >
            {opt.label}
          </button>
        ))}
      </div>
    </div>
  );
}

export function FilterSidebar({
  filters,
  agents,
  onChange,
}: {
  filters: TicketFilters;
  agents: Agent[];
  onChange: (f: TicketFilters) => void;
}) {
  const set = (key: keyof TicketFilters) => (v: string | undefined) =>
    onChange({ ...filters, [key]: v });

  const hasFilters = Object.values(filters).some(Boolean);

  return (
    <aside className="w-56 shrink-0 border-r bg-white h-full overflow-y-auto px-4 py-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-sm font-semibold text-gray-800">Filters</h2>
        {hasFilters && (
          <button
            onClick={() => onChange({})}
            className="text-xs text-blue-600 hover:underline"
          >
            Clear all
          </button>
        )}
      </div>

      <FilterGroup
        label="Status"
        value={filters.status}
        onChange={set("status")}
        options={STATUSES.map((s) => ({ value: s, label: s.replace("_", " ") }))}
      />
      <FilterGroup
        label="Priority"
        value={filters.priority}
        onChange={set("priority")}
        options={PRIORITIES.map((p) => ({ value: p, label: p }))}
      />
      <FilterGroup
        label="Sentiment"
        value={filters.sentiment}
        onChange={set("sentiment")}
        options={SENTIMENTS.map((s) => ({
          value: s,
          label: { positive: "😊 positive", neutral: "😐 neutral", negative: "😟 negative", angry: "😠 angry" }[s] || s,
        }))}
      />

      <div className="mb-6">
        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">Assignee</p>
        <div className="flex flex-col gap-1">
          <button
            onClick={() => set("assigned_to")(filters.assigned_to === "none" ? undefined : "none")}
            className={`text-left text-sm px-3 py-1.5 rounded-md transition-colors ${
              filters.assigned_to === "none"
                ? "bg-blue-100 text-blue-700 font-medium"
                : "text-gray-600 hover:bg-gray-100"
            }`}
          >
            Unassigned
          </button>
          {agents.map((a) => (
            <button
              key={a.id}
              onClick={() =>
                set("assigned_to")(
                  filters.assigned_to === String(a.id) ? undefined : String(a.id)
                )
              }
              className={`text-left text-sm px-3 py-1.5 rounded-md transition-colors flex items-center gap-2 ${
                filters.assigned_to === String(a.id)
                  ? "bg-blue-100 text-blue-700 font-medium"
                  : "text-gray-600 hover:bg-gray-100"
              }`}
            >
              <span
                className="w-4 h-4 rounded-full shrink-0"
                style={{ backgroundColor: a.color }}
              />
              {a.name.split(" ")[0]}
            </button>
          ))}
        </div>
      </div>
    </aside>
  );
}
