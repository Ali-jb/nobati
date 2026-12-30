// Small pieces used by more than one screen here.
import { useId } from 'react';
import type { Member } from '../../gen/api';

const COLOURS: Record<string, string> = { teal: 'm1', night: 'm2', peach: 'm3', glow: 'm4', leaf: 'm5' };

/** The first letter of the name on the member's colour (HOUSE-3). The name is always shown beside it. */
export function Avatar({ member, mini }: { member: Member; mini?: boolean }) {
  return (
    <span className={`av ${COLOURS[member.colour] ?? 'm1'}${mini ? ' mini' : ''}`} aria-hidden="true">
      {[...member.name][0]}
    </span>
  );
}

/** A house that fills with light from the floor up. `share` is from 0 to 1. */
export function Gauge({ share }: { share: number }) {
  const clip = useId();
  return (
    <svg
      className="gauge"
      style={{ '--v': share } as React.CSSProperties}
      viewBox="24 26 100 100"
      aria-hidden="true"
    >
      <clipPath id={clip}>
        <path d="M28 72l46-42 46 42v40a10 10 0 0 1-10 10H38a10 10 0 0 1-10-10z" />
      </clipPath>
      <g clipPath={`url(#${clip})`}>
        <rect className="empty-house" x="24" y="26" width="100" height="100" />
        <rect className="light" x="24" y="30" width="100" height="92" />
        <path className="door" d="M60 122V104a14 14 0 0 1 28 0v18z" />
      </g>
    </svg>
  );
}
