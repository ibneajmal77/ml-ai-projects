"use client";

import { Ticket } from "@/types";
import { TicketCard } from "./TicketCard";

export function TicketList({
  tickets,
  loading,
}: {
  tickets: Ticket[];
  loading: boolean;
}) {
  if (loading) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-400 text-sm">
        Loading tickets...
      </div>
    );
  }
  if (tickets.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-64 text-gray-400">
        <span className="text-4xl mb-3">📭</span>
        <p className="text-sm">No tickets match your filters</p>
      </div>
    );
  }
  return (
    <div className="divide-y divide-gray-100">
      {tickets.map((t) => (
        <TicketCard key={t.id} ticket={t} />
      ))}
    </div>
  );
}
