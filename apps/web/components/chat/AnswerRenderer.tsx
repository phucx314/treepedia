'use client';

import { useRef, useCallback, useState, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { useAppStore } from '@/lib/store/useAppStore';
import type { Message } from '@/types';

interface AnswerRendererProps {
  message: Message;
  isLatest?: boolean;
}

export function AnswerRenderer({ message, isLatest }: AnswerRendererProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const setTextSelection = useAppStore((s) => s.setTextSelection);
  const activeNodeId = useAppStore((s) => s.activeNodeId);

  const handleMouseUp = useCallback(() => {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || !sel.toString().trim()) return;

    const selectedText = sel.toString().trim();
    const container = containerRef.current;
    if (!container || !sel.rangeCount) return;

    const range = sel.getRangeAt(0);
    const rect = range.getBoundingClientRect();

    // Calculate offsets relative to the full text content
    const fullText = message.content;
    const startOffset = fullText.indexOf(selectedText);
    if (startOffset === -1) return;

    setTextSelection({
      text: selectedText,
      startOffset,
      endOffset: startOffset + selectedText.length,
      messageId: message.id,
      nodeId: message.node_id,
      x: rect.left + rect.width / 2,
      y: rect.top - 10,
    });
  }, [message, setTextSelection]);

  return (
    <div
      ref={containerRef}
      onMouseUp={handleMouseUp}
      style={{ cursor: 'text', userSelect: 'text' }}
    >
      <div className="prose-treepedia">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {message.content}
        </ReactMarkdown>
      </div>
    </div>
  );
}
