import axios from 'axios';
import type {
  Session,
  SessionWithTree,
  RootQuestionRequest,
  CreateBranchRequest,
  FollowUpRequest,
  Message,
  TreeNode,
} from '@/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000,
});

// ─── Sessions ──────────────────────────────────────────────────────────────

export async function createSession(title: string): Promise<Session> {
  const { data } = await api.post<Session>('/sessions', { title });
  return data;
}

export async function getSessions(): Promise<Session[]> {
  const { data } = await api.get<Session[]>('/sessions');
  return data;
}

export async function getSession(sessionId: string): Promise<SessionWithTree> {
  const { data } = await api.get<SessionWithTree>(`/sessions/${sessionId}`);
  return data;
}

// ─── Root Question ──────────────────────────────────────────────────────────

export async function askRootQuestion(
  sessionId: string,
  req: RootQuestionRequest
): Promise<TreeNode> {
  const { data } = await api.post<TreeNode>(`/sessions/${sessionId}/root-question`, req);
  return data;
}

// ─── Branches ──────────────────────────────────────────────────────────────

export async function createBranch(
  sessionId: string,
  req: CreateBranchRequest
): Promise<TreeNode> {
  const { data } = await api.post<TreeNode>(`/sessions/${sessionId}/branches`, req);
  return data;
}

// ─── Follow-up messages ────────────────────────────────────────────────────

export async function sendFollowUp(
  sessionId: string,
  nodeId: string,
  req: FollowUpRequest
): Promise<{ user_message: Message; assistant_message: Message }> {
  const { data } = await api.post(
    `/sessions/${sessionId}/nodes/${nodeId}/messages`,
    req
  );
  return data;
}

// ─── Health ────────────────────────────────────────────────────────────────

export async function checkHealth(): Promise<{ status: string; db: string }> {
  const { data } = await api.get('/health');
  return data;
}
