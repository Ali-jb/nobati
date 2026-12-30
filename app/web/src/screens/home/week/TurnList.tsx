// The rest of the week, in the order of the view (SCREEN-22).
import { useId } from 'react';
import { Button } from 'react-aria-components';
import type { Turn, View } from '../../../gen/api';
import { t, weekday } from '../../../text';
import { Pill } from '../../../ui/Pill';
import { nameOf } from './pick';

/** Who and when. An open turn shows no person, and the view names none for someone else's offer. */
export function personDay(view: View, turn: Turn): string {
  const day = weekday(turn.date);
  const name = turn.state === 'open' ? '' : nameOf(view, turn.owner);
  return name ? t('common.person_day', { name, day }) : day;
}

export function StatePill({ turn }: { turn: Turn }) {
  if (turn.state === 'done') return <Pill variant="ok">{t('week.state_done')}</Pill>;
  if (turn.state === 'open') return <Pill variant="open">{t('week.state_open')}</Pill>;
  if (turn.state === 'offered') return <Pill variant="open">{t('week.state_offered')}</Pill>;
  return null;
}

interface Props {
  view: View;
  turns: readonly Turn[];
  onOpen: (turn: string) => void;
}

export function TurnList({ view, turns, onOpen }: Props) {
  const title = useId();
  if (turns.length === 0) return null;
  return (
    <section aria-labelledby={title}>
      <h2 id={title}>{t('week.rest')}</h2>
      {turns.map((turn) => (
        <Button key={turn.id} className="line" data-about={turn.id} onPress={() => onOpen(turn.id)}>
          <b>{turn.name}</b>
          <span>
            {personDay(view, turn)}
            <StatePill turn={turn} />
          </span>
        </Button>
      ))}
    </section>
  );
}
