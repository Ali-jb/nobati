import type { Chore } from '../../../gen/api';
import { t } from '../../../text';

/** Who does a chore and how often (SCREEN-29). */
export function summary(chore: Pick<Chore, 'type' | 'days'>): string {
  const who = t(`chore.${chore.type}`);
  if (chore.type !== 'turn' && chore.type !== 'split') return who;
  return `${who}${t('common.comma')}${t('chore.times_a_week', { n: chore.days.length })}`;
}
