'use client';

import { useEffect, useRef, useState } from 'react';
import { useAppStore } from '@/lib/store/useAppStore';
import { useCreateBranch } from '@/lib/api/hooks';

interface BranchPopoverProps {
  sessionId: string;
}

export function BranchPopover({ sessionId }: BranchPopoverProps) {
  const textSelection = useAppStore((s) => s.textSelection);
  const clearTextSelection = useAppStore((s) => s.clearTextSelection);
  const setActiveNodeId = useAppStore((s) => s.setActiveNodeId);
  const currentSession = useAppStore((s) => s.currentSession);
  const addNodeToSession = useAppStore((s) => s.addNodeToSession);
  const [question, setQuestion] = useState('');
  const [isExpanded, setIsExpanded] = useState(false);
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const createBranch = useCreateBranch(sessionId);

  useEffect(() => {
    if (textSelection) {
      setIsExpanded(false);
      setQuestion('');
    }
  }, [textSelection]);

  useEffect(() => {
    if (isExpanded && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isExpanded]);

  if (!textSelection) return null;

  const handleCreate = async () => {
    if (!textSelection || createBranch.isPending) return;

    try {
      const result = await createBranch.mutateAsync({
        parentNodeId: textSelection.nodeId,
        sourceMessageId: textSelection.messageId,
        selectedText: textSelection.text,
        selectedStartOffset: textSelection.startOffset,
        selectedEndOffset: textSelection.endOffset,
        question: question.trim() || `Explain: ${textSelection.text}`,
      });
      addNodeToSession(result);
      clearTextSelection();
      setActiveNodeId(result.id);
    } catch (err) {
      console.error('Failed to create branch:', err);
    }
  };

  const style: React.CSSProperties = {
    position: 'fixed',
    left: Math.min(Math.max(textSelection.x - 160, 16), window.innerWidth - 336),
    top: Math.max(textSelection.y - 20, 16),
    zIndex: 1000,
    width: isExpanded ? 320 : 'auto',
    background: 'var(--bg-elevated)',
    border: '1px solid var(--border-active)',
    borderRadius: 'var(--radius-lg)',
    boxShadow: 'var(--shadow-glow), var(--shadow-lg)',
    padding: 12,
    animation: 'fadeIn 0.15s ease',
  };

  return (
    <div style={style} onClick={(e) => e.stopPropagation()}>
      {!isExpanded ? (
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'nowrap' }}>
          <div style={{
            fontSize: 12,
            color: 'var(--text-secondary)',
            maxWidth: 140,
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap',
          }}>
            "{textSelection.text.slice(0, 40)}{textSelection.text.length > 40 ? '…' : ''}"
          </div>
          <button
            className="btn-primary"
            style={{ fontSize: 12, padding: '6px 12px', whiteSpace: 'nowrap' }}
            onClick={() => setIsExpanded(true)}
          >
            🌿 Explain this
          </button>
          <button
            className="btn-icon"
            onClick={clearTextSelection}
            title="Dismiss"
          >
            ✕
          </button>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {/* Selected text */}
          <div style={{
            fontSize: 12,
            color: 'var(--accent-secondary)',
            background: 'rgba(6,182,212,0.1)',
            border: '1px solid rgba(6,182,212,0.2)',
            borderRadius: 'var(--radius-sm)',
            padding: '6px 10px',
            fontStyle: 'italic',
            lineHeight: 1.5,
          }}>
            "{textSelection.text}"
          </div>

          {/* Question input */}
          <textarea
            ref={inputRef}
            className="input-field"
            placeholder="Ask a focused question about this… (optional)"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleCreate();
              }
            }}
            rows={2}
            style={{ fontSize: 13 }}
          />

          <div style={{ display: 'flex', gap: 8, justifyContent: 'flex-end' }}>
            <button
              className="btn-ghost"
              style={{ fontSize: 12 }}
              onClick={clearTextSelection}
            >
              Cancel
            </button>
            <button
              className="btn-primary"
              style={{ fontSize: 12 }}
              onClick={handleCreate}
              disabled={createBranch.isPending}
            >
              {createBranch.isPending ? (
                <span className="pulse-dot">
                  <span /><span /><span />
                </span>
              ) : (
                '🌿 Create Branch'
              )}
            </button>
          </div>

          {createBranch.isError && (
            <div style={{ fontSize: 12, color: 'var(--accent-danger)' }}>
              Failed to create branch. Please try again.
            </div>
          )}
        </div>
      )}
    </div>
  );
}
