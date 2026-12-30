// Which screen "back" shows (SCREEN-2). The step itself always comes from the view.
import type { View } from '../../gen/api';

export type Screen = Exclude<View['step'], 'home'>;

/** The chores that get a rating (SETUP-6). */
export function rated(view: View) {
  return view.chores.filter((chore) => chore.type === 'turn' || chore.type === 'split');
}

export function previous(screen: Screen, view: View): Screen | null {
  // Someone moving in only rates, waits and agrees (SETUP-1); a sample house has no invite screen.
  const arriving = view.me.status === 'arriving';
  const isReady = view.setup?.total != null;
  const beforeGuess = arriving || view.demo ? null : 'invite';
  const beforeRate = arriving ? null : isReady ? 'total' : 'guess';
  switch (screen) {
    case 'chores':
      return null;
    case 'invite':
      return 'chores';
    case 'guess':
    case 'total':
      return beforeGuess;
    case 'rate':
      return beforeRate;
    case 'wait':
    case 'agree':
      return rated(view).length > 0 ? 'rate' : beforeRate;
  }
}
