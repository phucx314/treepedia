import type { Metadata } from 'next';
import './globals.css';
import { Providers } from './providers';

export const metadata: Metadata = {
  title: 'Treepedia — Branching AI Learning',
  description:
    'Ask questions, highlight concepts, and branch into focused explanations. Treepedia turns linear AI chat into a living knowledge tree.',
  keywords: ['learning', 'AI', 'knowledge tree', 'branching chat'],
  openGraph: {
    title: 'Treepedia — Branching AI Learning',
    description: 'Build your knowledge tree with AI-powered branching explanations.',
    type: 'website',
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body suppressHydrationWarning>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
