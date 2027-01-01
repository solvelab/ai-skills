import type { Message } from "./messages.ts";

export interface Conversation {
  title: string;
  messages: Message[];
}
