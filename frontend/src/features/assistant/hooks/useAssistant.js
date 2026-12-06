"use client";

import { useCallback, useState } from "react";
import { errorMessage } from "@/shared/utils/format";
import { ask, getConversation } from "../services/assistantApi";

/** Chat state for the Creator Assistant: messages, sending, and the conversation id. */
export function useAssistant() {
  const [messages, setMessages] = useState([]);
  const [conversationId, setConversationId] = useState(null);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);

  const send = useCallback(
    async (question) => {
      const text = question.trim();
      if (!text || sending) return;
      setError(null);
      setSending(true);
      setMessages((m) => [...m, { role: "user", content: text }]);
      try {
        const reply = await ask(text, conversationId);
        setConversationId(reply.conversation_id);
        setMessages((m) => [...m, { role: "assistant", content: reply.answer, citations: reply.citations ?? [] }]);
      } catch (err) {
        setError(errorMessage(err, "The assistant couldn't answer. Try again."));
      } finally {
        setSending(false);
      }
    },
    [conversationId, sending],
  );

  const open = useCallback(async (id) => {
    const conv = await getConversation(id);
    setConversationId(conv.id);
    setMessages(conv.messages ?? []);
  }, []);

  const reset = useCallback(() => {
    setConversationId(null);
    setMessages([]);
  }, []);

  return { messages, send, sending, error, open, reset, conversationId };
}
