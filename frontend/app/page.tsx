"use client";

import { useEffect, useState, useCallback } from "react";
import { Ticket, Agent, TicketFilters } from "@/types";
import { getTickets, getAgents } from "@/lib/api";
import { FilterSidebar } from "@/components/FilterSidebar";
import { TicketList } from "@/components/TicketList";

export default function InboxPage() {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [filters, setFilters] = useState<TicketFilters>({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getAgents().then(setAgents).catch(console.error);
  }, []);

  const fetchTickets = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getTickets(filters);
      setTickets(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    fetchTickets();
  }, [fetchTickets]);

  const criticalCount = tickets.filter((t) => t.priority === "critical" && t.status === "open").length;
  const angryCount = tickets.filter((t) => t.sentiment === "angry" && t.status === "open").length;

  return (
    <div className="flex h-full overflow-hidden">
      <FilterSidebar filters={filters} agents={agents} onChange={setFilters} />

      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Header bar */}
        <div className="bg-white border-b px-6 py-3 flex items-center gap-4 shrink-0">
          <div>
            <h1 className="font-semibold text-gray-800">
              Ticket Inbox
              <span className="ml-2 text-sm font-normal text-gray-500">
                {loading ? "..." : `${tickets.length} tickets`}
              </span>
            </h1>
          </div>
          <div className="flex items-center gap-3 ml-auto text-xs">
            {criticalCount > 0 && (
              <span className="bg-red-100 text-red-700 px-2 py-1 rounded-full font-medium">
                🔴 {criticalCount} critical open
              </span>
            )}
            {angryCount > 0 && (
              <span className="bg-orange-100 text-orange-700 px-2 py-1 rounded-full font-medium">
                😠 {angryCount} angry open
              </span>
            )}
          </div>
        </div>

        {/* Ticket list */}
        <div className="flex-1 overflow-y-auto bg-white">
          <TicketList tickets={tickets} loading={loading} />
        </div>
      </main>
    </div>
  );
}
