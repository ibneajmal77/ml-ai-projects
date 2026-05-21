const config: Record<string, { dot: string; label: string }> = {
  open: { dot: "bg-blue-500", label: "Open" },
  in_progress: { dot: "bg-yellow-500", label: "In Progress" },
  resolved: { dot: "bg-green-500", label: "Resolved" },
  closed: { dot: "bg-gray-400", label: "Closed" },
};

export function StatusBadge({ status }: { status: string }) {
  const { dot, label } = config[status] ?? config.open;
  return (
    <span className="flex items-center gap-1.5 text-sm text-gray-600">
      <span className={`w-2 h-2 rounded-full ${dot}`} />
      {label}
    </span>
  );
}
