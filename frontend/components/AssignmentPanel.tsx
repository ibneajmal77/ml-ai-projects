"use client";

import { Agent, Ticket } from "@/types";
import { AgentAvatar } from "./AgentAvatar";

export function AssignmentPanel({
  ticket,
  agents,
  onAssign,
}: {
  ticket: Ticket;
  agents: Agent[];
  onAssign: (agentId: number | null) => void;
}) {
  return (
    <div className="bg-white border rounded-lg p-4">
      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
        Assigned To
      </p>
      <div className="flex items-center gap-2 mb-3">
        <AgentAvatar agent={ticket.agent} size="md" />
        <span className="text-sm text-gray-700 font-medium">
          {ticket.agent ? ticket.agent.name : "Unassigned"}
        </span>
      </div>
      <select
        className="w-full text-sm border rounded-md px-2 py-1.5 text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
        value={ticket.assigned_to ?? ""}
        onChange={(e) => onAssign(e.target.value ? Number(e.target.value) : null)}
      >
        <option value="">Unassigned</option>
        {agents.map((a) => (
          <option key={a.id} value={a.id}>
            {a.name}
          </option>
        ))}
      </select>
    </div>
  );
}
