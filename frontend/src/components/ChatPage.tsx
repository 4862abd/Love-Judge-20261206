import type { FormEvent } from "react";
import type { DisplayMessage } from "../types/chat";

type ChatPageProps = {
  question: string;
  messages: DisplayMessage[];
  sending: boolean;
  error: string | null;
  onQuestionChange: (question: string) => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
};

function cleanAnswerText(content: string): string {
  return content
    .replace(/^\s*책임\s*비율\s*[:：].*$/gim, "")
    .replace(/^\s*#{1,6}\s*/gm, "")
    .replace(/^\s*[-*•]\s+/gm, "")
    .replace(/[*_`~]/g, "")
    .replace(/^\s*\d+[.)]\s+/gm, "")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

export default function ChatPage({
  question,
  messages,
  sending,
  error,
  onQuestionChange,
  onSubmit,
}: ChatPageProps) {
  return (
    <section className="chat-card" aria-labelledby="page-title">
      <header>
        <p className="eyebrow">LOVE COURT · COUPLE DISPUTE</p>
        <h1 id="page-title">연애법정</h1>
        <p className="description">애인 사이의 시시비비를 가볍게 따져보고, 비슷한 사례를 함께 찾아봐요.</p>
        <p className="role-guide"><strong>A</strong>는 질문한 사람, <strong>B</strong>는 질문 대상인 애인입니다.</p>
      </header>

      <section className="messages" aria-live="polite">
        {messages.length === 0 ? (
          <p className="empty-message">아직 다툼 이야기가 없습니다.</p>
        ) : (
          messages.map((message, index) => (
            <article className={`message ${message.role}`} key={`${message.role}-${index}`}>
              <strong>{message.role === "user" ? "질문" : "챗봇"}</strong>
              {message.responsibility && (
                <div className="responsibility" aria-label="A와 B의 잘못 비율">
                  <strong>잘못 비율 · A: 질문한 사람 / B: 애인</strong>
                  <div className="responsibility-bars">
                    <span style={{ width: `${message.responsibility.a}%` }}>
                      A {message.responsibility.a}%
                    </span>
                    <span style={{ width: `${message.responsibility.b}%` }}>
                      B {message.responsibility.b}%
                    </span>
                  </div>
                </div>
              )}
              <p>{message.role === "assistant" ? cleanAnswerText(message.content) : message.content}</p>
              {message.sources && message.sources.length > 0 && (
                <div className="sources">
                  <strong>참고한 사건</strong>
                  {message.sources.map((source) => (
                    <span key={`${source.case_id}-${source.title}`}>
                      {source.case_id} | {source.title}
                    </span>
                  ))}
                </div>
              )}
            </article>
          ))
        )}
      </section>

      {error && <p className="error-message">{error}</p>}

      <form className="question-form" onSubmit={onSubmit}>
        <label htmlFor="question">A의 상황 설명</label>
        <div className="input-row">
          <input
            id="question"
            value={question}
            onChange={(event) => onQuestionChange(event.target.value)}
            placeholder="A가 겪은 상황과 B의 행동을 설명해 주세요."
            disabled={sending}
          />
          <button type="submit" disabled={sending}>
            {sending ? "따져보는 중..." : "시시비비 묻기"}
          </button>
        </div>
      </form>
    </section>
  );
}
