'use client';

import { useEffect, useRef, useState } from 'react';
import { useAppStore } from '@/lib/store/useAppStore';
import { useAskRootQuestion, useSession } from '@/lib/api/hooks';

interface RootQuestionInputProps {
  sessionId: string;
  compact?: boolean;
}

export function RootQuestionInput({ sessionId, compact = false }: RootQuestionInputProps) {
  const [question, setQuestion] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const setIsAiLoading = useAppStore((s) => s.setIsAiLoading);
  const setActiveNodeId = useAppStore((s) => s.setActiveNodeId);
  const addNodeToSession = useAppStore((s) => s.addNodeToSession);
  const askRoot = useAskRootQuestion(sessionId);

  const handleSubmit = async () => {
    const q = question.trim();
    if (!q || askRoot.isPending) return;

    setIsAiLoading(true);
    try {
      const result = await askRoot.mutateAsync({ question: q });
      addNodeToSession(result);
      setQuestion('');
      setActiveNodeId(result.id);
    } catch (err) {
      console.error('Root question failed:', err);
    } finally {
      setIsAiLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  if (compact) {
    return (
      <div style={{
        display: 'flex',
        gap: 8,
        background: 'var(--bg-elevated)',
        border: '1px solid var(--border-default)',
        borderRadius: 'var(--radius-lg)',
        padding: 6,
        boxShadow: 'var(--shadow-lg)',
        backdropFilter: 'blur(12px)',
      }}>
        <textarea
          ref={textareaRef}
          className="input-field"
          style={{
            background: 'transparent',
            border: 'none',
            flex: 1,
            padding: '8px 12px',
            resize: 'none',
            fontSize: 14,
            minHeight: 38,
            maxHeight: 120,
          }}
          placeholder="Follow-up root question… (Enter to send)"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={1}
        />
        <button
          className="btn-primary"
          onClick={handleSubmit}
          disabled={askRoot.isPending || !question.trim()}
          style={{ borderRadius: 'var(--radius-md)', alignSelf: 'flex-end' }}
        >
          {askRoot.isPending ? (
            <span className="pulse-dot"><span /><span /><span /></span>
          ) : (
            '→'
          )}
        </button>
      </div>
    );
  }

  return (
    <div style={{ width: '100%' }}>
      <div style={{
        display: 'flex',
        flexDirection: 'column',
        gap: 10,
      }}>
        <textarea
          ref={textareaRef}
          className="input-field"
          placeholder="What do you want to learn? e.g. 'Explain transformer architecture'"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          rows={3}
          style={{ fontSize: 14, resize: 'none' }}
        />
        <button
          className="btn-primary"
          onClick={handleSubmit}
          disabled={askRoot.isPending || !question.trim()}
          style={{ alignSelf: 'flex-end' }}
        >
          {askRoot.isPending ? (
            <>
              <span className="pulse-dot"><span /><span /><span /></span>
              Thinking…
            </>
          ) : (
            '🌱 Ask Root Question'
          )}
        </button>
      </div>
    </div>
  );
}
