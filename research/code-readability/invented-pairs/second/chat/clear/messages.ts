export interface Message {
  author: string;
  text: string;
  sentAt: Date;
}

export function byDate(messages: Message[]): Message[] {
  return [...messages].sort((a, b) => a.sentAt.getTime() - b.sentAt.getTime());
}
