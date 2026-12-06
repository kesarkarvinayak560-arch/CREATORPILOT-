"use client";

import { useEffect, useRef, useState } from "react";
import { Card, buttonClass } from "@/components/ui";

const SUGGESTIONS = ["What should I post this week?", "Why did my last video underperform?", "Give me 3 Shorts ideas from my best video"];

/** Chat with the assistant; answers cite the creator's own ideas and reviews. */
export function ChatPanel({ messages, onSend, sending, error }) {
  const [text, setText] = useState("");
  const end = useRef(null);
  // Braces matter: newer browsers return a Promise from scrollIntoView, and an
  // effect may only return a cleanup function.
  useEffect(() => {
    end.current?.scrollIntoView({ block: "end" });
  }, [messages.length]);

  function submit(e) {
    e.preventDefault();
    onSend(text);
    setText("");
  }

  return (
    <Card className="flex flex-col gap-4">
      <div className="cp-chat-scroll flex flex-col gap-3" aria-live="polite">
        {!messages.length && (
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS.map((s) => (
              <button key={s} type="button" onClick={() => onSend(s)} className={buttonClass("secondary")}>
                {s}
              </button>
            ))}
          </div>
        )}
        {messages.map((m, i) => (
          <div
            key={i}
            className={`max-w-[85%] rounded-2xl px-4 py-3 ${m.role === "user" ? "self-end bg-marigold-soft" : "self-start bg-chip"}`}
          >
            <p className="whitespace-pre-wrap">{m.content}</p>
            {m.citations?.length > 0 && (
              <p className="mt-2 text-[12px] text-muted">Based on: {m.citations.map((c) => c.title ?? c.id).join(", ")}</p>
            )}
          </div>
        ))}
        {sending && <div className="self-start rounded-2xl bg-chip px-4 py-3 text-muted">Thinking...</div>}
        <div ref={end} />
      </div>
      {error && <p role="alert" className="text-sm text-bad">{error}</p>}
      <form onSubmit={submit} className="flex gap-2">
        <label htmlFor="assistant-q" className="sr-only">
          Ask the assistant
        </label>
        <input
          id="assistant-q"
          value={text}
          onChange={(e) => setText(e.target.value)}
          maxLength={2000}
          placeholder="Ask about your channel, ideas or a video..."
          className="flex-1 rounded-xl border border-line bg-surface p-3"
        />
        <button disabled={sending || !text.trim()} className={buttonClass("primary")}>
          Send
        </button>
      </form>
    </Card>
  );
}
