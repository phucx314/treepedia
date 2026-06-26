'use client';

import { useCallback, useEffect } from 'react';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  addEdge,
  BackgroundVariant,
  MarkerType,
  type Connection,
  type Edge,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { useAppStore } from '@/lib/store/useAppStore';
import type { TreeNode } from '@/types';
import { TreeNodeCard } from './TreeNodeCard';

// ─── Types ──────────────────────────────────────────────────────────────────

type TreeNodeData = { node: TreeNode };
type FlowNode = {
  id: string;
  type: string;
  position: { x: number; y: number };
  data: TreeNodeData;
};

const nodeTypes = { treeNode: TreeNodeCard };

// ─── Layout helpers ─────────────────────────────────────────────────────────

function layoutNodes(treeNodes: TreeNode[], flowNodes: FlowNode[]): FlowNode[] {
  const childrenMap = new Map<string | null, TreeNode[]>();

  treeNodes.forEach((n) => {
    const parent = n.parent_node_id ?? null;
    if (!childrenMap.has(parent)) childrenMap.set(parent, []);
    childrenMap.get(parent)!.push(n);
  });

  const X_GAP = 320;
  const Y_GAP = 200;
  const positions = new Map<string, { x: number; y: number }>();

  function place(nodeId: string | null, x: number, y: number, width: number): void {
    const children = childrenMap.get(nodeId) ?? [];
    if (nodeId) positions.set(nodeId, { x, y });
    if (children.length === 0) return;
    const childWidth = width / children.length;
    let cx = x - width / 2 + childWidth / 2;
    children.forEach((child) => {
      place(child.id, cx, y + Y_GAP, childWidth);
      cx += childWidth;
    });
  }

  const totalWidth = Math.max(treeNodes.length * X_GAP, X_GAP);
  place(null, totalWidth / 2, 60, totalWidth);

  return flowNodes.map((fn) => {
    const pos = positions.get(fn.id);
    return pos ? { ...fn, position: pos } : fn;
  });
}

function buildFlowElements(treeNodes: TreeNode[]): {
  nodes: FlowNode[];
  edges: Edge[];
} {
  const flowNodes: FlowNode[] = treeNodes.map((node) => ({
    id: node.id,
    type: 'treeNode',
    position: { x: 0, y: 0 },
    data: { node },
  }));

  const flowEdges: Edge[] = treeNodes
    .filter((n) => n.parent_node_id)
    .map((n) => ({
      id: `edge-${n.parent_node_id}-${n.id}`,
      source: n.parent_node_id!,
      target: n.id,
      type: 'smoothstep',
      animated: false,
      style: { stroke: 'rgba(124,58,237,0.5)', strokeWidth: 2 },
      markerEnd: {
        type: MarkerType.ArrowClosed,
        color: 'rgba(124,58,237,0.6)',
        width: 16,
        height: 16,
      },
    }));

  const positioned = layoutNodes(treeNodes, flowNodes);
  return { nodes: positioned, edges: flowEdges };
}

// ─── Component ──────────────────────────────────────────────────────────────

interface BranchGraphProps {
  sessionId: string;
}

export function BranchGraph({ sessionId: _sessionId }: BranchGraphProps) {
  const currentSession = useAppStore((s) => s.currentSession);
  const setActiveNodeId = useAppStore((s) => s.setActiveNodeId);

  // Use `any` cast here because @xyflow/react requires its own NodeData generic
  // which conflicts with strict inference. The actual data type is TreeNodeData.
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [nodes, setNodes, onNodesChange] = useNodesState<any>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);

  useEffect(() => {
    if (!currentSession) return;
    const { nodes: fn, edges: fe } = buildFlowElements(currentSession.nodes);
    setNodes(fn);
    setEdges(fe);
  }, [currentSession, setNodes, setEdges]);

  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  );

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const onNodeClick = useCallback(
    (_: React.MouseEvent, node: { id: string }) => {
      setActiveNodeId(node.id);
    },
    [setActiveNodeId]
  );

  return (
    <div style={{ width: '100%', height: '100%' }}>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        onNodeClick={onNodeClick}
        fitView
        fitViewOptions={{ padding: 0.3 }}
        minZoom={0.2}
        maxZoom={2}
        style={{ background: 'var(--bg-base)' }}
      >
        <Background
          variant={BackgroundVariant.Dots}
          gap={24}
          size={2}
          color="rgba(255,255,255,0.3)"
        />
        <Controls />
        <MiniMap
          nodeColor={(node) => {
            const d = node.data as TreeNodeData | undefined;
            return d?.node?.type === 'root'
              ? 'rgba(124,58,237,0.6)'
              : 'rgba(6,182,212,0.5)';
          }}
          style={{
            background: 'var(--bg-elevated)',
            border: '1px solid var(--border-default)',
            borderRadius: 'var(--radius-md)',
          }}
        />
      </ReactFlow>
    </div>
  );
}
