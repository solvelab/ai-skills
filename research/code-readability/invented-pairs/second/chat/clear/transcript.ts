import type { Conversation } from "./conversation.ts";
import { byDate } from "./messages.ts";

export function transcript(conversation: Conversation): string {
  // Oldest first.
  const messages = byDate(conversation.messages);
  const lines = messages.map((message) => `${message.author}: ${message.text}`);
  return [conversation.title, ...lines].join("\n");
}
