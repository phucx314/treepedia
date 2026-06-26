'use client';

import { memo } from 'react';
import { Handle, Position, type NodeProps } from '@xyflow/react';
import { useAppStore } from '@/lib/store/useAppStore';
import type { TreeNode } from '@/types';

interface TreeNodeCardData {
  node: TreeNode;
}

export const TreeNodeCard = memo(function TreeNodeCard({
  data,
  selected,
}: NodeProps) {
  const { node } = data as unknown as TreeNodeCardData;
  const activeNodeId = useAppStore((s) => s.activeNodeId);
  const isActive = activeNodeId === node.id;
  const isRoot = node.type === 'root';

  const messages = node.messages || [];
  const lastMsg = messages
    .filter((m) => m.role === 'assistant')
    .at(-1);
  const preview = lastMsg?.content.slice(0, 90).trim() + (lastMsg && lastMsg.content.length > 90 ? '…' : '');
  const msgCount = messages.filter((m) => m.role !== 'system').length;

  return (
    <>
      <Handle type="target" position={Position.Top} style={{ opacity: 0 }} />

      <div
        style={{
          width: 260,
          background: isActive
            ? 'linear-gradient(135deg, rgba(124,58,237,0.25), rgba(6,182,212,0.1))'
            : 'var(--bg-elevated)',
          border: isActive
            ? '1.5px solid rgba(124,58,237,0.7)'
            : selected
            ? '1.5px solid var(--border-active)'
            : '1px solid var(--border-default)',
          borderRadius: 'var(--radius-lg)',
          padding: '14px 16px',
          boxShadow: isActive
            ? '0 0 24px rgba(124,58,237,0.3), var(--shadow-lg)'
            : 'var(--shadow-md)',
          transition: 'all 0.2s ease',
          cursor: 'pointer',
          userSelect: 'none',
        }}
      >
        {/* Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
          <span className={isRoot ? 'tag tag-root' : 'tag tag-branch'}>
            {isRoot ? '🌱 Root' : '🌿 Branch'}
          </span>
          {msgCount > 0 && (
            <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>
              {msgCount} msg{msgCount !== 1 ? 's' : ''}
            </span>
          )}
        </div>

        {/* Title */}
        <div style={{
          fontWeight: 600,
          fontSize: 13,
          color: 'var(--text-primary)',
          marginBottom: node.selected_text || preview ? 8 : 0,
          lineHeight: 1.4,
          wordBreak: 'break-word',
        }}>
          {node.title || 'Untitled'}
        </div>

        {/* Selected text badge */}
        {node.selected_text && (
          <div style={{
            fontSize: 11,
            color: 'var(--accent-secondary)',
            background: 'rgba(6,182,212,0.1)',
            border: '1px solid rgba(6,182,212,0.2)',
            borderRadius: 'var(--radius-sm)',
            padding: '3px 8px',
            marginBottom: preview ? 8 : 0,
            fontStyle: 'italic',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap',
          }}>
            "{node.selected_text.slice(0, 50)}{node.selected_text.length > 50 ? '…' : ''}"
          </div>
        )}

        {/* Answer preview */}
        {preview && (
          <div style={{
            fontSize: 11,
            color: 'var(--text-muted)',
            lineHeight: 1.5,
            overflow: 'hidden',
            display: '-webkit-box',
            WebkitLineClamp: 2,
            WebkitBoxOrient: 'vertical',
          }}>
            {preview}
          </div>
        )}

        {/* No content yet */}
        {!preview && msgCount === 0 && (
          <div style={{ fontSize: 11, color: 'var(--text-muted)', fontStyle: 'italic' }}>
            Ask a question to start…
          </div>
        )}
      </div>

      <Handle type="source" position={Position.Bottom} style={{ opacity: 0 }} />
    </>
  );
});
