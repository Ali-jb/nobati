import type { ReactNode } from 'react';

interface Props {
  /** ok: done. open: still open. */
  variant?: 'plain' | 'ok' | 'open';
  about?: string;
  children: ReactNode;
}

export function Pill({ variant = 'plain', about, children }: Props) {
  return (
    <span className={variant === 'plain' ? 'chip' : `chip ${variant}`} data-about={about}>
      {children}
    </span>
  );
}
