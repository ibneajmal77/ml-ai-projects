"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import { TicketWithMessages, Agent } from "@/types";
import { getTicket, getAgents, patchTicket, postMessage, generateDraft } from "@/lib/api";
import { PriorityBadge } from "@/components/PriorityBadge";
import { SentimentBadge } from "@/components/SentimentBadge";
import { StatusBadge } from "@/components/StatusBadge";
import { AssignmentPanel } from "@/components/AssignmentPanel";
import { MessageThread } from "@/components/MessageThread";
import { ReplyPanel } from "@/components/ReplyPanel";

const PRIORITIES = ["low", "medium", "high", "critical"];
const STATUSES = ["open", "in_progress", "resolved", "closed"];

export default function TicketDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [ticket, setTicket] = useState<TicketWithMessages | null>(null);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchTicket = useCallback(async () => {
    try {
      const data = await getTicket(Number(id));
      setTicket(data);
    } catch {
      setError("Ticket not found.");
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    fetchTicket();
    getAgents().then(setAgents).catch(console.error);
  }, [fetchTicket]);

  async function handleStatusChange(status: string) {
    if (!ticket) return;
    const updated = await patchTicket(ticket.id, { status });
    setTicket((prev) => prev ? { ...prev, ...updated } : prev);
  }

  async function handlePriorityChange(priority: string) {
    if (!ticket) return;
    const updated = await patchTicket(ticket.id, { priority });
    setTicket((prev) => prev ? { ...prev, ...updated } : prev);
  }

  async function handleAssign(agentId: number | null) {
    if (!ticket) return;
    const updated = await patchTicket(ticket.id, { assigned_to: agentId });
    const agent = agents.find((a) => a.id === agentId) ?? null;
    setTicket((prev) => prev ? { ...prev, ...updated, agent } : prev);
  }

  async function handleSend(body: string) {
    if (!ticket) return;
    const msg = await postMessage(ticket.id, { author: "Support Agent", body });
    setTicket((prev) => prev ? { ...prev, messages: [...prev.messages, msg] } : prev);
  }

  async function handleGenerateDraft(): Promise<string> {
    if (!ticket) return "";
    const { draft } = await generateDraft(ticket.id);
    return draft;
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full text-gray-400">
        Loading ticket...
      </div>
    );
  }

  if (error || !ticket) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-gray-400 gap-3">
        <span className="text-4xl">🚫</span>
        <p>{error ?? "Something went wrong."}</p>
        <button onClick={() => router.push("/")} className="text-blue-600 text-sm hover:underline">
          ← Back to inbox
        </button>
      </div>
    );
  }

  return (
    <div className="flex h-full overflow-hidden">
      {/* Main content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top bar */}
        <div className="bg-white border-b px-6 py-3 shrink-0">
          <div className="flex items-center gap-3 mb-1">
            <button
              onClick={() => router.push("/")}
              className="text-sm text-gray-500 hover:text-blue-600 transition-colors"
            >
              ← Inbox
            </button>
            <span className="text-gray-300">/</span>
            <span className="text-sm text-gray-500">#{ticket.id}</span>
          </div>
          <div className="flex items-start gap-4">
            <h1 className="text-lg font-semibold text-gray-900 flex-1 leading-snug">
              {ticket.subject}
            </h1>
            {/* Status selector */}
            <select
              className="text-sm border rounded-md px-2 py-1 text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={ticket.status}
              onChange={(e) => handleStatusChange(e.target.value)}
            >
              {STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s.replace("_", " ")}
                </option>
              ))}
            </select>
            {/* Priority selector */}
            <select
              className="text-sm border rounded-md px-2 py-1 text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
              value={ticket.priority}
              onChange={(e) => handlePriorityChange(e.target.value)}
            >
              {PRIORITIES.map((p) => (
                <option key={p} value={p}>
                  {p}
                </option>
              ))}
            </select>
          </div>

          {/* Badges row */}
          <div className="flex items-center gap-2 mt-2 flex-wrap">
            <StatusBadge status={ticket.status} />
            <PriorityBadge priority={ticket.priority} />
            <SentimentBadge sentiment={ticket.sentiment} reason={ticket.sentiment_reason ?? undefined} />
            <span className="text-xs text-gray-400 ml-auto">
              {ticket.customer_name} · {ticket.customer_email}
            </span>
          </div>
        </div>

        {/* Scrollable body */}
        <div className="flex-1 overflow-y-auto px-6 py-6 flex flex-col gap-6">
          {/* Original message */}
          <div className="bg-gray-50 border rounded-lg p-4">
            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">
              Original Message
            </p>
            <p className="text-sm text-gray-800 whitespace-pre-wrap leading-relaxed">{ticket.body}</p>
          </div>

          {/* Sentiment hint banner */}
          {ticket.sentiment && (
            <div
              className={`rounded-lg p-3 text-sm flex items-start gap-2 border ${
                ticket.sentiment === "angry"
                  ? "bg-red-50 border-red-200 text-red-800"
                  : ticket.sentiment === "negative"
                  ? "bg-yellow-50 border-yellow-200 text-yellow-800"
                  : ticket.sentiment === "positive"
                  ? "bg-green-50 border-green-200 text-green-800"
                  : "bg-gray-50 border-gray-200 text-gray-700"
              }`}
            >
              <span className="text-lg">
                {{ positive: "😊", neutral: "😐", negative: "😟", angry: "😠" }[ticket.sentiment]}
              </span>
              <div>
                <span className="font-semibold capitalize">Sentiment: {ticket.sentiment}</span>
                {ticket.sentiment_reason && (
                  <p className="text-xs mt-0.5 opacity-80">{ticket.sentiment_reason}</p>
                )}
              </div>
            </div>
          )}

          {/* Thread */}
          <div>
            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-4">
              Conversation ({ticket.messages.length} messages)
            </p>
            <MessageThread messages={ticket.messages} customerName={ticket.customer_name} />
          </div>

          {/* Reply panel */}
          <ReplyPanel onSend={handleSend} onGenerateDraft={handleGenerateDraft} />
        </div>
      </div>

      {/* Right sidebar */}
      <aside className="w-64 shrink-0 border-l bg-white overflow-y-auto px-4 py-6 flex flex-col gap-4">
        <AssignmentPanel ticket={ticket} agents={agents} onAssign={handleAssign} />

        {/* Ticket metadata */}
        <div className="bg-white border rounded-lg p-4">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
            Details
          </p>
          <dl className="text-xs text-gray-600 flex flex-col gap-2">
            <div>
              <dt className="font-semibold text-gray-500">Ticket ID</dt>
              <dd>#{ticket.id}</dd>
            </div>
            <div>
              <dt className="font-semibold text-gray-500">Customer</dt>
              <dd>{ticket.customer_name}</dd>
            </div>
            <div>
              <dt className="font-semibold text-gray-500">Email</dt>
              <dd className="truncate">{ticket.customer_email}</dd>
            </div>
            <div>
              <dt className="font-semibold text-gray-500">Created</dt>
              <dd>
                {new Date(ticket.created_at).toLocaleDateString("en-US", {
                  month: "short",
                  day: "numeric",
                  year: "numeric",
                })}
              </dd>
            </div>
            <div>
              <dt className="font-semibold text-gray-500">Last updated</dt>
              <dd>
                {new Date(ticket.updated_at).toLocaleDateString("en-US", {
                  month: "short",
                  day: "numeric",
                  year: "numeric",
                })}
              </dd>
            </div>
          </dl>
        </div>
      </aside>
    </div>
  );
}
