"use client";

import { useEffect } from "react";
import { PageHeader, buttonClass } from "@/components/ui";
import { useAsync } from "@/shared/hooks/useAsync";
import { AssistantNav } from "../components/AssistantNav";
import { ChatPanel } from "../components/ChatPanel";
import { useAssistant } from "../hooks/useAssistant";
import { listConversations } from "../services/assistantApi";

/** Creator Assistant chat, grounded in the creator's ideas, reviews and profile. */
export function AssistantPage() {
  const chat = useAssistant();
  const history = useAsync(listConversations, { immediate: true, args: [] });
  const reloadHistory = history.run;
  // A first message creates a conversation; refresh "Recent" so it shows up.
  useEffect(() => {
    if (chat.conversationId) reloadHistory();
  }, [chat.conversationId, reloadHistory]);
  return (
    <div className="flex flex-col gap-7">
      <PageHeader
        title="Creator Assistant"
        subtitle="Ask what to make, when to post, or why a video worked. Answers use your own data."
        action={
          <button type="button" onClick={chat.reset} className={buttonClass("ghost")}>
            New chat
          </button>
        }
      />
      <AssistantNav />
      <div className="grid gap-5 lg:grid-cols-[1fr_3fr]">
        <aside className="flex flex-col gap-2">
          <span className="text-sm font-semibold text-muted">Recent</span>
          {(history.data ?? []).map((c) => (
            <button
              key={c.id}
              type="button"
              onClick={() => chat.open(c.id)}
              className={`${buttonClass(c.id === chat.conversationId ? "secondary" : "ghost")} justify-start text-left`}
            >
              {c.title}
            </button>
          ))}
          {!history.data?.length && <span className="text-sm text-muted">No chats yet.</span>}
        </aside>
        <ChatPanel messages={chat.messages} onSend={chat.send} sending={chat.sending} error={chat.error} />
      </div>
    </div>
  );
}
