'use client';

import { use, useEffect, useRef, useState } from 'react';
import { useSession } from '@/lib/api/hooks';
import { useAppStore } from '@/lib/store/useAppStore';
import { BranchGraph } from '@/components/graph/BranchGraph';
import { ChatPanel } from '@/components/chat/ChatPanel';
import { RootQuestionInput } from '@/components/chat/RootQuestionInput';
import { BranchPopover } from '@/components/chat/BranchPopover';
import { Topbar } from '@/components/ui/Topbar';

interface Props {
  params: Promise<{ sessionId: string }>;
}

export default function SessionPage({ params }: Props) {
  const { sessionId } = use(params);
  const { data: session, isLoading, error } = useSession(sessionId);
  const setCurrentSession = useAppStore((s) => s.setCurrentSession);
  const isPanelOpen = useAppStore((s) => s.isPanelOpen);
  const activeNodeId = useAppStore((s) => s.activeNodeId);

  // Sync session to store
  useEffect(() => {
    if (session) setCurrentSession(session);
  }, [session, setCurrentSession]);

  if (isLoading) {
    return (
      <div style={{
        height: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center',
        flexDirection: 'column', gap: 16, color: 'var(--text-muted)',
      }}>
        <div className="pulse-dot"><span /><span /><span /></div>
        <span style={{ fontSize: 14 }}>Loading session…</span>
      </div>
    );
  }

  if (error || !session) {
    return (
      <div style={{
        height: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center',
        flexDirection: 'column', gap: 12, color: 'var(--text-muted)',
      }}>
        <div style={{ fontSize: 32 }}>🌿</div>
        <div style={{ color: 'var(--text-secondary)' }}>Session not found</div>
        <a href="/" className="btn-ghost" style={{ textDecoration: 'none' }}>← Go home</a>
      </div>
    );
  }

  const hasRootQuestion = session.nodes.length > 0;

  return (
    <div style={{ height: '100vh', display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      <Topbar session={session} />

      <div style={{ flex: 1, position: 'relative', overflow: 'hidden' }}>
        {/* Full-screen graph */}
        <BranchGraph sessionId={sessionId} />

        {/* Empty state overlay */}
        {!hasRootQuestion && (
          <div style={{
            position: 'absolute', inset: 0,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            pointerEvents: 'none',
          }}>
            <div style={{
              textAlign: 'center',
              background: 'var(--bg-glass)',
              backdropFilter: 'blur(16px)',
              border: '1px solid var(--border-subtle)',
              borderRadius: 'var(--radius-xl)',
              padding: '40px 48px',
              maxWidth: 480,
              pointerEvents: 'auto',
            }}>
              <div style={{ fontSize: 40, marginBottom: 16 }}>🌱</div>
              <h2 style={{ fontSize: 20, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 10 }}>
                Start Learning
              </h2>
              <p style={{ fontSize: 14, color: 'var(--text-secondary)', marginBottom: 24, lineHeight: 1.6 }}>
                Ask a question below to create your root node. Then highlight any term in the answer to branch deeper.
              </p>
              <RootQuestionInput sessionId={sessionId} />
            </div>
          </div>
        )}

        {/* Branch popover (floats above graph) */}
        <BranchPopover sessionId={sessionId} />

        {/* Slide-in chat panel */}
        {isPanelOpen && activeNodeId && (
          <ChatPanel sessionId={sessionId} nodeId={activeNodeId} />
        )}

        {/* Bottom question bar when root exists */}
        {hasRootQuestion && !isPanelOpen && (
          <div style={{
            position: 'absolute', bottom: 24, left: '50%', transform: 'translateX(-50%)',
            width: 'min(580px, calc(100vw - 48px))',
            zIndex: 10,
          }}>
            <RootQuestionInput sessionId={sessionId} compact />
          </div>
        )}
      </div>
    </div>
  );
}
