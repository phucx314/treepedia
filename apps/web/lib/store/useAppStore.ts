import { create } from 'zustand';
import type { SessionWithTree, TreeNode, TextSelection } from '@/types';

interface AppState {
  // Current session
  currentSession: SessionWithTree | null;
  setCurrentSession: (session: SessionWithTree | null) => void;

  // Active node (the one shown in the slide-in panel)
  activeNodeId: string | null;
  setActiveNodeId: (nodeId: string | null) => void;

  // Text selection for branch creation
  textSelection: TextSelection | null;
  setTextSelection: (selection: TextSelection | null) => void;
  clearTextSelection: () => void;

  // Slide-in panel open state
  isPanelOpen: boolean;
  setIsPanelOpen: (open: boolean) => void;

  // Loading states
  isAiLoading: boolean;
  setIsAiLoading: (loading: boolean) => void;

  // Helpers
  getActiveNode: () => TreeNode | null;
  updateNodeMessages: (nodeId: string, updater: (node: TreeNode) => TreeNode) => void;
  addNodeToSession: (node: TreeNode) => void;
}

export const useAppStore = create<AppState>((set, get) => ({
  currentSession: null,
  setCurrentSession: (session) => set({ currentSession: session }),

  activeNodeId: null,
  setActiveNodeId: (nodeId) =>
    set({ activeNodeId: nodeId, isPanelOpen: nodeId !== null }),

  textSelection: null,
  setTextSelection: (selection) => set({ textSelection: selection }),
  clearTextSelection: () => set({ textSelection: null }),

  isPanelOpen: false,
  setIsPanelOpen: (open) => set({ isPanelOpen: open }),

  isAiLoading: false,
  setIsAiLoading: (loading) => set({ isAiLoading: loading }),

  getActiveNode: () => {
    const { currentSession, activeNodeId } = get();
    if (!currentSession || !activeNodeId) return null;
    return currentSession.nodes.find((n) => n.id === activeNodeId) ?? null;
  },

  updateNodeMessages: (nodeId, updater) => {
    set((state) => {
      if (!state.currentSession) return state;
      return {
        currentSession: {
          ...state.currentSession,
          nodes: state.currentSession.nodes.map((n) =>
            n.id === nodeId ? updater(n) : n
          ),
        },
      };
    });
  },

  addNodeToSession: (node) => {
    set((state) => {
      if (!state.currentSession) return state;
      return {
        currentSession: {
          ...state.currentSession,
          nodes: [...state.currentSession.nodes, node],
        },
      };
    });
  },
}));
