'use client';

import Link from 'next/link';
import { useAppStore } from '@/lib/store/useAppStore';
import type { Session } from '@/types';

interface TopbarProps {
  session: Session;
}

export function Topbar({ session }: TopbarProps) {
  const isAiLoading = useAppStore((s) => s.isAiLoading);
  const isPanelOpen = useAppStore((s) => s.isPanelOpen);

  return (
    <header style={{
      height: 52,
      display: 'flex',
      alignItems: 'center',
      padding: '0 16px',
      borderBottom: '1px solid var(--border-subtle)',
      background: 'rgba(10, 11, 15, 0.85)',
      backdropFilter: 'blur(12px)',
      zIndex: 200,
      flexShrink: 0,
      gap: 12,
    }}>
      {/* Logo / Home */}
      <Link href="/" style={{ textDecoration: 'none', display: 'flex', alignItems: 'center', gap: 6 }}>
        <span style={{ fontSize: 20 }}>🌳</span>
        <span style={{ fontWeight: 700, fontSize: 15, color: 'var(--text-primary)', letterSpacing: '-0.02em' }}>
          Tree<span className="gradient-text">pedia</span>
        </span>
      </Link>

      <div style={{ width: 1, height: 20, background: 'var(--border-default)' }} />

      {/* Session title */}
      <div style={{
        flex: 1,
        fontSize: 14,
        fontWeight: 500,
        color: 'var(--text-secondary)',
        overflow: 'hidden',
        textOverflow: 'ellipsis',
        whiteSpace: 'nowrap',
      }}>
        {session.title || 'Untitled Session'}
      </div>

      {/* AI status */}
      {isAiLoading && (
        <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, color: 'var(--accent-primary-light)' }}>
          <div className="pulse-dot"><span /><span /><span /></div>
          Generating…
        </div>
      )}

      {/* Tips */}
      <div style={{
        fontSize: 11,
        color: 'var(--text-muted)',
        display: 'flex',
        alignItems: 'center',
        gap: 6,
        padding: '4px 10px',
        background: 'var(--bg-glass)',
        border: '1px solid var(--border-subtle)',
        borderRadius: 999,
      }}>
        <span>💡</span>
        Highlight text to branch
      </div>
    </header>
  );
}
