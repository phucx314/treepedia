import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import * as api from '@/lib/api/client';
import type {
  RootQuestionRequest,
  CreateBranchRequest,
  FollowUpRequest,
} from '@/types';

// ─── Sessions ──────────────────────────────────────────────────────────────

export function useSessions() {
  return useQuery({
    queryKey: ['sessions'],
    queryFn: api.getSessions,
    staleTime: 30_000,
  });
}

export function useSession(sessionId: string | null) {
  return useQuery({
    queryKey: ['session', sessionId],
    queryFn: () => api.getSession(sessionId!),
    enabled: !!sessionId,
    staleTime: 10_000,
  });
}

export function useCreateSession() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (title: string) => api.createSession(title),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['sessions'] });
    },
  });
}

// ─── Root Question ──────────────────────────────────────────────────────────

export function useAskRootQuestion(sessionId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (req: RootQuestionRequest) => api.askRootQuestion(sessionId, req),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['session', sessionId] });
    },
  });
}

// ─── Branch ────────────────────────────────────────────────────────────────

export function useCreateBranch(sessionId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (req: CreateBranchRequest) => api.createBranch(sessionId, req),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['session', sessionId] });
    },
  });
}

// ─── Follow-up ─────────────────────────────────────────────────────────────

export function useSendFollowUp(sessionId: string, nodeId: string) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (req: FollowUpRequest) =>
      api.sendFollowUp(sessionId, nodeId, req),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['session', sessionId] });
    },
  });
}
