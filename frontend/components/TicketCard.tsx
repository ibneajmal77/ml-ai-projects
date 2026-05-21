"use client";

import Link from "next/link";
import { Ticket } from "@/types";
import { PriorityBadge } from "./PriorityBadge";
import { SentimentBadge } from "./SentimentBadge";
import { StatusBadge } from "./StatusBadge";
import { AgentAvatar } from "./AgentAvatar";

function timeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

export function TicketCard({ ticket }: { ticket: Ticket }) {
  const isCritical = ticket.priority === "critical";
  return (
    <Link href={`/tickets/${ticket.id}`}>
      <div
        className={`group px-5 py-4 border-b hover:bg-gray-50 cursor-pointer transition-colors ${
          isCritical ? "border-l-4 border-l-red-500" : "border-l-4 border-l-transparent"
        }`}
      >
        {/* Row 1: subject + time */}
        <div className="flex items-start justify-between gap-4 mb-1.5">
          <span className="font-medium text-gray-900 text-sm leading-snug group-hover:text-blue-600 transition-colors line-clamp-1">
            {ticket.subject}
          </span>
          <span className="text-xs text-gray-400 shrink-0">{timeAgo(ticket.created_at)}</span>
        </div>

        {/* Row 2: customer + body preview */}
        <p className="text-xs text-gray-500 mb-2 line-clamp-1">
          <span className="font-medium text-gray-600">{ticket.customer_name}</span>
          {" — "}
          {ticket.body}
        </p>

        {/* Row 3: badges + avatar */}
        <div className="flex items-center gap-2 flex-wrap">
          <StatusBadge status={ticket.status} />
          <PriorityBadge priority={ticket.priority} />
          <SentimentBadge sentiment={ticket.sentiment} reason={ticket.sentiment_reason} />
          <div className="ml-auto">
            <AgentAvatar agent={ticket.agent} />
          </div>
        </div>
      </div>
    </Link>
  );
}
