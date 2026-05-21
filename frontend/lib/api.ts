import axios from "axios";
import { Agent, Ticket, TicketWithMessages, Message, TicketFilters } from "@/types";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
});

export async function getTickets(filters: TicketFilters = {}): Promise<Ticket[]> {
  const params = new URLSearchParams();
  if (filters.status) params.append("status", filters.status);
  if (filters.priority) params.append("priority", filters.priority);
  if (filters.sentiment) params.append("sentiment", filters.sentiment);
  if (filters.assigned_to) params.append("assigned_to", filters.assigned_to);
  const { data } = await api.get(`/tickets?${params.toString()}`);
  return data;
}

export async function getTicket(id: number): Promise<TicketWithMessages> {
  const { data } = await api.get(`/tickets/${id}`);
  return data;
}

export async function patchTicket(
  id: number,
  payload: { status?: string; priority?: string; assigned_to?: number | null }
): Promise<Ticket> {
  const { data } = await api.patch(`/tickets/${id}`, payload);
  return data;
}

export async function getAgents(): Promise<Agent[]> {
  const { data } = await api.get("/agents");
  return data;
}

export async function postMessage(
  ticketId: number,
  payload: { author: string; body: string }
): Promise<Message> {
  const { data } = await api.post(`/tickets/${ticketId}/messages`, payload);
  return data;
}

export async function generateDraft(ticketId: number): Promise<{ draft: string }> {
  const { data } = await api.post("/ai/draft", { ticket_id: ticketId });
  return data;
}
