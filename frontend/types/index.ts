export interface Agent {
  id: number;
  name: string;
  email: string;
  color: string;
  created_at: string;
}

export interface Message {
  id: number;
  ticket_id: number;
  author: string;
  body: string;
  created_at: string;
}

export interface Ticket {
  id: number;
  subject: string;
  body: string;
  customer_name: string;
  customer_email: string;
  status: "open" | "in_progress" | "resolved" | "closed";
  priority: "low" | "medium" | "high" | "critical";
  sentiment: "positive" | "neutral" | "negative" | "angry" | null;
  sentiment_reason: string | null;
  assigned_to: number | null;
  agent: Agent | null;
  created_at: string;
  updated_at: string;
}

export interface TicketWithMessages extends Ticket {
  messages: Message[];
}

export interface TicketFilters {
  status?: string;
  priority?: string;
  sentiment?: string;
  assigned_to?: string;
}
