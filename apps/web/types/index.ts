// Core domain types for Treepedia

export type NodeType = 'root' | 'branch';
export type MessageRole = 'user' | 'assistant' | 'system';

export interface Session {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface Message {
  id: string;
  session_id: string;
  node_id: string;
  role: MessageRole;
  content: string;
  metadata?: Record<string, unknown>;
  created_at: string;
}

export interface TreeNode {
  id: string;
  session_id: string;
  parent_node_id: string | null;
  source_message_id: string | null;
  type: NodeType;
  title: string;
  selected_text: string | null;
  selected_start_offset: number | null;
  selected_end_offset: number | null;
  created_at: string;
  updated_at: string;
  messages: Message[];
  children?: TreeNode[];
}

export interface SessionWithTree extends Session {
  nodes: TreeNode[];
}

// Request types
export interface RootQuestionRequest {
  question: string;
}

export interface CreateBranchRequest {
  parentNodeId: string;
  sourceMessageId: string;
  selectedText: string;
  selectedStartOffset: number;
  selectedEndOffset: number;
  question: string;
}

export interface FollowUpRequest {
  content: string;
}

// UI-specific types
export interface TextSelection {
  text: string;
  startOffset: number;
  endOffset: number;
  messageId: string;
  nodeId: string;
  x: number;
  y: number;
}
