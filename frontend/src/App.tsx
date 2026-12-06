import type { FormEvent } from "react";
import { useState } from "react";

import { sendChat } from "./api/chat";
import AdminPage from "./components/AdminPage";
import ChatPage from "./components/ChatPage";
import type { DisplayMessage } from "./types/chat";

export default function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<DisplayMessage[]>([]);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [page, setPage] = useState<"chat" | "admin">("chat");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const trimmedQuestion = question.trim();
    if (!trimmedQuestion || sending) return;

    setSending(true);
    setError(null);
    const history = messages.map(({ role, content }) => ({ role, content }));
    try {
      const response = await sendChat(trimmedQuestion, history);
      setMessages((current) => [
        ...current,
        { role: "user", content: trimmedQuestion },
        {
          role: "assistant",
          content: response.answer,
          sources: response.sources,
          responsibility: response.responsibility,
        },
      ]);
      setQuestion("");
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "답변 요청 실패");
    } finally {
      setSending(false);
    }
  }

  return (
    <main className="app-shell">
      <nav className="top-nav" aria-label="페이지 선택">
        <button className={page === "chat" ? "active" : ""} onClick={() => setPage("chat")}>
          채팅
        </button>
        <button className={page === "admin" ? "active" : ""} onClick={() => setPage("admin")}>
          관리자
        </button>
      </nav>
      {page === "chat" ? (
        <ChatPage
          question={question}
          messages={messages}
          sending={sending}
          error={error}
          onQuestionChange={setQuestion}
          onSubmit={handleSubmit}
        />
      ) : (
        <AdminPage />
      )}
    </main>
  );
}
