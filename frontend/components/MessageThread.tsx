"use client";

import { Message } from "@/types";

function formatTime(dateStr: string) {
  return new Date(dateStr).toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function MessageThread({
  messages,
  customerName,
}: {
  messages: Message[];
  customerName: string;
}) {
  if (messages.length === 0) {
    return (
      <div className="text-sm text-gray-400 text-center py-8">
        No replies yet
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      {messages.map((msg) => {
        const isCustomer = msg.author === "customer" || msg.author === customerName;
        return (
          <div
            key={msg.id}
            className={`flex ${isCustomer ? "justify-start" : "justify-end"}`}
          >
            <div
              className={`max-w-[75%] rounded-2xl px-4 py-3 text-sm ${
                isCustomer
                  ? "bg-gray-100 text-gray-800 rounded-tl-sm"
                  : "bg-blue-600 text-white rounded-tr-sm"
              }`}
            >
              <p className={`text-xs font-semibold mb-1 ${isCustomer ? "text-gray-500" : "text-blue-200"}`}>
                {isCustomer ? customerName : msg.author}
              </p>
              <p className="whitespace-pre-wrap leading-relaxed">{msg.body}</p>
              <p className={`text-xs mt-1 ${isCustomer ? "text-gray-400" : "text-blue-300"}`}>
                {formatTime(msg.created_at)}
              </p>
            </div>
          </div>
        );
      })}
    </div>
  );
}
