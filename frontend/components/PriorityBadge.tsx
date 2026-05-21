const styles: Record<string, string> = {
  low: "bg-gray-100 text-gray-600",
  medium: "bg-blue-100 text-blue-700",
  high: "bg-orange-100 text-orange-700",
  critical: "bg-red-100 text-red-700 font-bold",
};

export function PriorityBadge({ priority }: { priority: string }) {
  return (
    <span
      className={`inline-flex items-center text-xs px-2 py-0.5 rounded-full ${
        styles[priority] ?? styles.medium
      }`}
    >
      {priority === "critical" && <span className="mr-1">🔴</span>}
      {priority}
    </span>
  );
}
