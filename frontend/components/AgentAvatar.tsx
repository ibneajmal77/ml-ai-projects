import { Agent } from "@/types";

export function AgentAvatar({
  agent,
  size = "sm",
}: {
  agent: Agent | null;
  size?: "sm" | "md";
}) {
  const dim = size === "sm" ? "w-6 h-6 text-xs" : "w-8 h-8 text-sm";
  if (!agent) {
    return (
      <span
        className={`${dim} rounded-full bg-gray-200 flex items-center justify-center text-gray-500`}
        title="Unassigned"
      >
        ?
      </span>
    );
  }
  const initials = agent.name
    .split(" ")
    .map((n) => n[0])
    .join("")
    .toUpperCase()
    .slice(0, 2);
  return (
    <span
      className={`${dim} rounded-full flex items-center justify-center text-white font-semibold`}
      style={{ backgroundColor: agent.color }}
      title={agent.name}
    >
      {initials}
    </span>
  );
}
