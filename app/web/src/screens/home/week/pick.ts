// Which card stands below the room (SCREEN-18). The view already says whose turn is what.
import type { Turn, View } from '../../../gen/api';

export type Picked =
  { kind: 'thanks' | 'today' | 'open' | 'offer'; turn: Turn } | { kind: 'nothing'; turn: null };

/** justDone is the turn I marked done a moment ago (SCREEN-20). */
export function pickCard(turns: readonly Turn[], justDone: string | null): Picked {
  const thanks = turns.find((turn) => turn.id === justDone && turn.state === 'done');
  if (thanks) return { kind: 'thanks', turn: thanks };
  const today = turns.find((turn) => turn.mine && (turn.state === 'today' || turn.state === 'offered'));
  if (today) return { kind: 'today', turn: today };
  const open = turns.find((turn) => turn.mine && turn.state === 'open');
  if (open) return { kind: 'open', turn: open };
  const offer = turns.find((turn) => !turn.mine && turn.can.includes('takeTurn'));
  return offer ? { kind: 'offer', turn: offer } : { kind: 'nothing', turn: null };
}

export function nameOf(view: View, id: string | null): string {
  const person = view.house.members.find((m) => m.id === id) ?? view.house.former.find((m) => m.id === id);
  return person?.name ?? '';
}
