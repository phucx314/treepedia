'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useSessions, useCreateSession } from '@/lib/api/hooks';
import type { Session } from '@/types';

function formatDate(iso: string) {
  const d = new Date(iso);
  return d.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function SessionCard({ session, onClick }: { session: Session; onClick: () => void }) {
  return (
    <button
      onClick={onClick}
      className="group w-full text-left"
      style={{
        background: 'var(--bg-glass)',
        border: '1px solid var(--border-subtle)',
        borderRadius: 'var(--radius-lg)',
        padding: '16px 20px',
        cursor: 'pointer',
        transition: 'all 0.2s ease',
      }}
      onMouseEnter={(e) => {
        (e.currentTarget as HTMLElement).style.borderColor = 'var(--border-active)';
        (e.currentTarget as HTMLElement).style.background = 'var(--bg-glass-hover)';
        (e.currentTarget as HTMLElement).style.transform = 'translateY(-2px)';
        (e.currentTarget as HTMLElement).style.boxShadow = 'var(--shadow-glow)';
      }}
      onMouseLeave={(e) => {
        (e.currentTarget as HTMLElement).style.borderColor = 'var(--border-subtle)';
        (e.currentTarget as HTMLElement).style.background = 'var(--bg-glass)';
        (e.currentTarget as HTMLElement).style.transform = 'translateY(0)';
        (e.currentTarget as HTMLElement).style.boxShadow = 'none';
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 12 }}>
        <div>
          <div style={{ fontWeight: 500, color: 'var(--text-primary)', marginBottom: 4 }}>
            {session.title || 'Untitled Session'}
          </div>
          <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>
            {formatDate(session.created_at)}
          </div>
        </div>
        <span style={{
          fontSize: 18,
          color: 'var(--text-muted)',
          transition: 'color 0.2s, transform 0.2s',
        }}>→</span>
      </div>
    </button>
  );
}

export default function HomePage() {
  const router = useRouter();
  const [title, setTitle] = useState('');
  const [creating, setCreating] = useState(false);

  const { data: sessions, isLoading } = useSessions();
  const createSession = useCreateSession();

  async function handleCreate() {
    if (creating) return;
    setCreating(true);
    try {
      const session = await createSession.mutateAsync(title.trim() || 'New Session');
      router.push(`/session/${session.id}`);
    } catch {
      setCreating(false);
    }
  }

  return (
    <main style={{
      minHeight: '100vh',
      background: 'var(--bg-base)',
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'flex-start',
      padding: '80px 24px 60px',
      overflow: 'auto',
    }}>
      {/* Hero */}
      <div style={{ textAlign: 'center', marginBottom: 56, maxWidth: 600 }}>
        <div style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: 8,
          padding: '4px 14px',
          background: 'rgba(124,58,237,0.15)',
          border: '1px solid rgba(124,58,237,0.25)',
          borderRadius: 999,
          marginBottom: 24,
          fontSize: 13,
          color: 'var(--accent-primary-light)',
          fontWeight: 500,
        }}>
          <span>🌱</span> AI-Powered Knowledge Trees
        </div>

        <h1 style={{
          fontSize: 'clamp(36px, 6vw, 60px)',
          fontWeight: 700,
          lineHeight: 1.1,
          marginBottom: 20,
          letterSpacing: '-0.03em',
        }}>
          <span className="gradient-text">Learn Deeper</span>
          <br />
          <span style={{ color: 'var(--text-primary)' }}>with Branching AI</span>
        </h1>

        <p style={{
          fontSize: 17,
          color: 'var(--text-secondary)',
          lineHeight: 1.7,
          marginBottom: 40,
        }}>
          Ask a question, get an AI answer, then highlight any concept to create
          a focused branch — without losing your original learning flow.
        </p>

        {/* New session form */}
        <div style={{
          display: 'flex',
          gap: 10,
          background: 'var(--bg-elevated)',
          border: '1px solid var(--border-default)',
          borderRadius: 'var(--radius-lg)',
          padding: 6,
          boxShadow: 'var(--shadow-lg)',
        }}>
          <input
            className="input-field"
            style={{ background: 'transparent', border: 'none', flex: 1, padding: '10px 12px' }}
            placeholder="Session title, e.g. 'Transformer Architecture'"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
          />
          <button
            className="btn-primary"
            onClick={handleCreate}
            disabled={creating || createSession.isPending}
            style={{ whiteSpace: 'nowrap', borderRadius: 'var(--radius-md)' }}
          >
            {creating ? '...' : '+ New Session'}
          </button>
        </div>
      </div>

      {/* Feature pills */}
      <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', justifyContent: 'center', marginBottom: 56 }}>
        {[
          ['🔀', 'Branching Context'],
          ['🔒', 'Context Isolation'],
          ['💾', 'Persisted Answers'],
          ['🤖', 'Multi-Provider AI'],
          ['🌳', 'Visual Tree Graph'],
        ].map(([icon, label]) => (
          <div key={label} style={{
            display: 'flex', alignItems: 'center', gap: 6,
            padding: '6px 14px',
            background: 'var(--bg-glass)',
            border: '1px solid var(--border-subtle)',
            borderRadius: 999,
            fontSize: 13,
            color: 'var(--text-secondary)',
          }}>
            <span>{icon}</span> {label}
          </div>
        ))}
      </div>

      {/* Recent sessions */}
      <div style={{ width: '100%', maxWidth: 640 }}>
        <div style={{
          display: 'flex', justifyContent: 'space-between', alignItems: 'center',
          marginBottom: 16,
        }}>
          <h2 style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
            Recent Sessions
          </h2>
        </div>

        {isLoading ? (
          <div style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '40px 0' }}>
            <div className="pulse-dot" style={{ justifyContent: 'center', marginBottom: 12 }}>
              <span /><span /><span />
            </div>
            Loading sessions…
          </div>
        ) : !sessions || sessions.length === 0 ? (
          <div style={{
            textAlign: 'center',
            color: 'var(--text-muted)',
            padding: '48px 24px',
            background: 'var(--bg-glass)',
            border: '1px dashed var(--border-subtle)',
            borderRadius: 'var(--radius-lg)',
          }}>
            <div style={{ fontSize: 32, marginBottom: 12 }}>🌱</div>
            <div style={{ fontWeight: 500, color: 'var(--text-secondary)', marginBottom: 6 }}>
              No sessions yet
            </div>
            <div style={{ fontSize: 13 }}>
              Create your first learning session above
            </div>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {sessions.slice().reverse().map((s) => (
              <SessionCard
                key={s.id}
                session={s}
                onClick={() => router.push(`/session/${s.id}`)}
              />
            ))}
          </div>
        )}
      </div>
    </main>
  );
}
