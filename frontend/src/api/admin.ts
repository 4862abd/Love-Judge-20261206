import { apiRequest } from "./client";
import type { IndexStatus } from "../types/chat";

export function getIndexStatus(): Promise<IndexStatus> {
  return apiRequest<IndexStatus>("/api/admin/index-status");
}

export function indexDocument(): Promise<IndexStatus> {
  return apiRequest<IndexStatus>("/api/admin/index", { method: "POST" });
}
