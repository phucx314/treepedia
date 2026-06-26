'use client';

import { useEffect, useRef, useState } from 'react';
import { useAppStore } from '@/lib/store/useAppStore';
import { useSendFollowUp } from '@/lib/api/hooks';
import { AnswerRenderer } from './AnswerRenderer';
import type { Message } from '@/types';

interface ChatPanelProps {
  sessionId: string;
  nodeId: string;
}

function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === 'user';
  const isSystem = message.role === 'system';
  if (isSystem) return null;

  return (
    <div style={{
      display: 'flex',
      flexDirection: isUser ? 'row-reverse' : 'row',
      gap: 10,
      alignItems: 'flex-start',
    }}>
      {/* Avatar */}
      <div style={{
        width: 28,
        height: 28,
        borderRadius: '50%',
        background: isUser
          ? 'linear-gradient(135deg, var(--accent-primary), #a855f7)'
          : 'linear-gradient(135deg, var(--accent-secondary), #0ea5e9)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontSize: 12,
        flexShrink: 0,
        marginTop: 2,
      }}>
        {isUser ? '👤' : '🤖'}
      </div>

      <div style={{ flex: 1, maxWidth: 'calc(100% - 44px)' }}>
        <div style={{
          background: isUser ? 'rgba(124,58,237,0.15)' : 'var(--bg-glass)',
          border: `1px solid ${isUser ? 'rgba(124,58,237,0.25)' : 'var(--border-subtle)'}`,
          borderRadius: isUser ? '16px 4px 16px 16px' : '4px 16px 16px 16px',
          padding: '10px 14px',
        }}>
          {isUser ? (
            <p style={{ fontSize: 14, color: 'var(--text-primary)', lineHeight: 1.6, wordBreak: 'break-word' }}>
              {message.content}
            </p>
          ) : (
            <AnswerRenderer message={message} isLatest />
          )}
        </div>
        <div style={{ fontSize: 10, color: 'var(--text-muted)', marginTop: 4, textAlign: isUser ? 'right' : 'left' }}>
          {new Date(message.created_at).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>
    </div>
  );
}

export function ChatPanel({ sessionId, nodeId }: ChatPanelProps) {
  const currentSession = useAppStore((s) => s.currentSession);
  const setActiveNodeId = useAppStore((s) => s.setActiveNodeId);
  const setIsPanelOpen = useAppStore((s) => s.setIsPanelOpen);
  const updateNodeMessages = useAppStore((s) => s.updateNodeMessages);
  const [followUp, setFollowUp] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const sendFollowUp = useSendFollowUp(sessionId, nodeId);

  const node = currentSession?.nodes.find((n) => n.id === nodeId);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [node?.messages]);

  const handleClose = () => {
    setIsPanelOpen(false);
    setActiveNodeId(null);
  };

  const handleSend = async () => {
    const content = followUp.trim();
    if (!content || sendFollowUp.isPending) return;
    setFollowUp('');
    try {
      const result = await sendFollowUp.mutateAsync({ content });
      updateNodeMessages(nodeId, (n) => ({
        ...n,
        messages: [...(n.messages || []), result.user_message, result.assistant_message],
      }));
    } catch (err) {
      console.error('Follow-up failed:', err);
    }
  };

  if (!node) return null;

  const nodeMessages = node.messages || [];
  const messages = nodeMessages.filter((m) => m.role !== 'system');
  const isRoot = node.type === 'root';

  return (
    <div
      className="animate-slide-in"
      style={{
        position: 'absolute',
        top: 0,
        right: 0,
        bottom: 0,
        width: 'min(480px, 45vw)',
        background: 'rgba(17, 19, 24, 0.9)',
        backdropFilter: 'blur(20px)',
        borderLeft: '1px solid var(--border-default)',
        display: 'flex',
        flexDirection: 'column',
        zIndex: 100,
        boxShadow: '-8px 0 32px rgba(0,0,0,0.5)',
      }}
    >
      {/* Panel header */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: 10,
        padding: '14px 16px',
        borderBottom: '1px solid var(--border-subtle)',
        flexShrink: 0,
      }}>
        <span className={isRoot ? 'tag tag-root' : 'tag tag-branch'}>
          {isRoot ? '🌱 Root' : '🌿 Branch'}
        </span>
        <div style={{
          flex: 1,
          fontWeight: 600,
          fontSize: 14,
          color: 'var(--text-primary)',
          overflow: 'hidden',
          textOverflow: 'ellipsis',
          whiteSpace: 'nowrap',
        }}>
          {node.title || 'Thread'}
        </div>
        <button className="btn-icon" onClick={handleClose} title="Close panel">
          ✕
        </button>
      </div>

      {/* Selected text context badge */}
      {node.selected_text && (
        <div style={{
          padding: '8px 16px',
          borderBottom: '1px solid var(--border-subtle)',
          background: 'rgba(6,182,212,0.05)',
        }}>
          <div style={{ fontSize: 10, color: 'var(--text-muted)', marginBottom: 3, textTransform: 'uppercase', letterSpacing: '0.06em' }}>
            Branched from
          </div>
          <div style={{
            fontSize: 12,
            color: 'var(--accent-secondary)',
            fontStyle: 'italic',
            overflow: 'hidden',
            textOverflow: 'ellipsis',
            whiteSpace: 'nowrap',
          }}>
            "{node.selected_text}"
          </div>
        </div>
      )}

      {/* Messages */}
      <div style={{
        flex: 1,
        overflowY: 'auto',
        padding: '16px',
        display: 'flex',
        flexDirection: 'column',
        gap: 14,
      }}>
        {messages.length === 0 ? (
          <div style={{
            flex: 1,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: 'var(--text-muted)',
            fontSize: 13,
            textAlign: 'center',
          }}>
            <div>
              <div style={{ fontSize: 24, marginBottom: 8 }}>💬</div>
              Ask a question to start this thread
            </div>
          </div>
        ) : (
          messages.map((m) => <MessageBubble key={m.id} message={m} />)
        )}

        {sendFollowUp.isPending && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--text-muted)', fontSize: 13 }}>
            <div className="pulse-dot"><span /><span /><span /></div>
            AI is thinking…
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Follow-up input */}
      <div style={{
        padding: '12px 16px',
        borderTop: '1px solid var(--border-subtle)',
        flexShrink: 0,
      }}>
        <div style={{
          display: 'flex',
          gap: 8,
          background: 'var(--bg-glass)',
          border: '1px solid var(--border-default)',
          borderRadius: 'var(--radius-lg)',
          padding: 4,
        }}>
          <textarea
            className="input-field"
            style={{
              background: 'transparent',
              border: 'none',
              flex: 1,
              padding: '8px 10px',
              resize: 'none',
              fontSize: 13,
              minHeight: 36,
              maxHeight: 120,
            }}
            placeholder={isRoot
              ? 'Follow up in root thread… (Enter to send)'
              : `Ask more about "${node.selected_text?.slice(0, 20)}…"` }
            value={followUp}
            onChange={(e) => setFollowUp(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            rows={1}
          />
          <button
            className="btn-primary"
            onClick={handleSend}
            disabled={sendFollowUp.isPending || !followUp.trim()}
            style={{ borderRadius: 'var(--radius-md)', alignSelf: 'flex-end', padding: '8px 12px' }}
          >
            {sendFollowUp.isPending ? '…' : '→'}
          </button>
        </div>
        <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 6, textAlign: 'center' }}>
          Highlight text in any answer to create a branch
        </div>
      </div>
    </div>
  );
}
