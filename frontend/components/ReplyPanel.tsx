"use client";

import { useState } from "react";

export function ReplyPanel({
  onSend,
  onGenerateDraft,
}: {
  onSend: (body: string) => Promise<void>;
  onGenerateDraft: () => Promise<string>;
}) {
  const [body, setBody] = useState("");
  const [drafting, setDrafting] = useState(false);
  const [sending, setSending] = useState(false);

  async function handleGenerateDraft() {
    setDrafting(true);
    try {
      const draft = await onGenerateDraft();
      setBody(draft);
    } finally {
      setDrafting(false);
    }
  }

  async function handleSend() {
    if (!body.trim()) return;
    setSending(true);
    try {
      await onSend(body);
      setBody("");
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="border rounded-lg bg-white p-4">
      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
        Reply
      </p>
      <textarea
        className="w-full border rounded-lg px-3 py-2 text-sm text-gray-800 resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 min-h-[120px]"
        placeholder="Write your reply..."
        value={body}
        onChange={(e) => setBody(e.target.value)}
      />
      <div className="flex items-center gap-2 mt-3">
        <button
          onClick={handleGenerateDraft}
          disabled={drafting}
          className="flex items-center gap-1.5 text-sm px-4 py-2 rounded-lg border border-blue-300 text-blue-700 hover:bg-blue-50 disabled:opacity-50 transition-colors"
        >
          {drafting ? (
            <>
              <span className="animate-spin">⟳</span>
              Generating...
            </>
          ) : (
            <>✨ Generate AI Draft</>
          )}
        </button>
        <button
          onClick={handleSend}
          disabled={sending || !body.trim()}
          className="ml-auto flex items-center gap-1.5 text-sm px-5 py-2 rounded-lg bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50 transition-colors"
        >
          {sending ? "Sending..." : "Send Reply →"}
        </button>
      </div>
    </div>
  );
}
