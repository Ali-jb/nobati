import type { View } from '../../../gen/api';

export type Change = View['changes'][number];

/** The name of someone in the house, or of someone who left. */
export function personName(view: View, id: string | null): string {
  const found = [...view.house.members, ...view.house.former].find((one) => one.id === id);
  return found?.name ?? '';
}

/** What a change is about: the chore, or the person who would leave. */
export function subject(view: View, change: Change): string {
  if (change.kind === 'remove_member') return personName(view, change.member);
  return change.chore?.name ?? view.chores.find((chore) => chore.id === change.chore_id)?.name ?? '';
}
