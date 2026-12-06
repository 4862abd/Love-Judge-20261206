import { useEffect, useState } from "react";

import { getIndexStatus, indexDocument } from "../api/admin";
import type { IndexStatus } from "../types/chat";

export default function AdminPage() {
  const [status, setStatus] = useState<IndexStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function refreshStatus() {
    try {
      setStatus(await getIndexStatus());
      setError(null);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "상태 조회 실패");
    }
  }

  useEffect(() => {
    void refreshStatus();
  }, []);

  async function handleIndex() {
    setLoading(true);
    setError(null);
    try {
      setStatus(await indexDocument());
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "문서 적재 실패");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="admin-card" aria-labelledby="admin-title">
      <p className="eyebrow">ADMIN</p>
      <h1 id="admin-title">RAG 지식베이스 관리</h1>
      <p className="description">
        지정된 판례 문서를 120토큰 단위로 Chunking하고 Embedding한 뒤 메모리 ChromaDB에 적재합니다.
      </p>
      <button type="button" onClick={handleIndex} disabled={loading}>
        {loading ? "문서 적재 중..." : "문서 적재·재적재"}
      </button>
      <button className="secondary-button" type="button" onClick={() => void refreshStatus()}>
        상태 새로고침
      </button>

      {error && <p className="error-message">{error}</p>}
      {status && (
        <dl className="status-list">
          <div><dt>상태</dt><dd>{status.status}</dd></div>
          <div><dt>문서</dt><dd>{status.document_name ?? "-"}</dd></div>
          <div><dt>Chunk 수</dt><dd>{status.chunk_count}</dd></div>
          <div><dt>메시지</dt><dd>{status.message ?? "-"}</dd></div>
        </dl>
      )}
    </section>
  );
}
