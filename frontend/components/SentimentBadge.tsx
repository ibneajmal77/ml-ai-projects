const config: Record<string, { emoji: string; style: string }> = {
  positive: { emoji: "😊", style: "bg-green-100 text-green-700" },
  neutral: { emoji: "😐", style: "bg-gray-100 text-gray-600" },
  negative: { emoji: "😟", style: "bg-yellow-100 text-yellow-700" },
  angry: { emoji: "😠", style: "bg-red-100 text-red-700" },
};

export function SentimentBadge({
  sentiment,
  reason,
}: {
  sentiment: string | null;
  reason?: string | null;
}) {
  if (!sentiment) {
    return <span className="text-xs text-gray-400">No sentiment</span>;
  }
  const { emoji, style } = config[sentiment] ?? config.neutral;
  return (
    <span
      title={reason ?? ""}
      className={`inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full cursor-default ${style}`}
    >
      {emoji} {sentiment}
    </span>
  );
}
