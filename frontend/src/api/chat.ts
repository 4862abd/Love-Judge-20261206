import { apiRequest } from "./client";
import type { ChatMessage, ChatResponse } from "../types/chat";

export function sendChat(
  question: string,
  messages: ChatMessage[],
): Promise<ChatResponse> {
  return apiRequest<ChatResponse>("/api/chat", {
    method: "POST",
    body: JSON.stringify({ question, messages }),
  });
}
