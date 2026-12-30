// One turn: who and when, and everything I can do with it (SCREEN-22).
import { useState } from 'react';
import type { Turn, View } from '../../../gen/api';
import { t, time, weekday } from '../../../text';
import { Button } from '../../../ui/Button';
import { Icon } from '../../../ui/Icon';
import { Panel } from '../../../ui/Panel';
import { nameOf } from './pick';
import { personDay, StatePill } from './TurnList';
import { ErrorLine, useTurnCommands } from './useTurnCommands';

interface Props {
  view: View;
  turn: Turn;
  onClose: () => void;
  onDone: (turn: string) => void;
  onCant: (turn: string) => void;
  onDraw: (turn: string) => void;
}

export function TurnPanel({ view, turn, onClose, onDone, onCant, onDraw }: Props) {
  const commands = useTurnCommands();
  const [thanked, setThanked] = useState(false);
  const can = (name: Turn['can'][number]) => turn.can.includes(name);
  const act = async (name: 'undoDone' | 'takeTurn' | 'finishCard') => {
    if (await commands.run(name, turn.id)) onClose();
  };
  // One brick button: the first of these that I can do.
  const main = (['markDone', 'takeTurn', 'finishCard', 'drawCard'] as const).find(can);
  const look = (name: string) => (name === main ? 'brick' : 'soft');

  return (
    <Panel title={turn.name} isOpen onClose={onClose} about={turn.id}>
      <p>
        {turn.state === 'done' && turn.done_at
          ? t('week.done_by', {
              name: nameOf(view, turn.done_by),
              day: weekday(turn.done_at),
              time: time(turn.done_at),
            })
          : personDay(view, turn)}
      </p>
      <p>
        <StatePill turn={turn} />
      </p>
      {turn.card && <p>{t('week.your_card', { card: turn.card })}</p>}
      <div className="one">
        {can('markDone') && (
          <Button {...commands.button('markDone')} onPress={() => onDone(turn.id)}>
            {t(turn.state === 'open' ? 'week.do_late' : 'week.done')}
          </Button>
        )}
        {can('takeTurn') && (
          <Button variant={look('takeTurn')} {...commands.button('takeTurn')} onPress={() => act('takeTurn')}>
            {t('week.take')}
          </Button>
        )}
        {can('finishCard') && (
          <Button
            variant={look('finishCard')}
            {...commands.button('finishCard')}
            onPress={() => act('finishCard')}
          >
            {t('week.card_done')}
          </Button>
        )}
        {can('drawCard') && (
          <Button variant={look('drawCard')} {...commands.button('drawCard')} onPress={() => onDraw(turn.id)}>
            {t('week.draw_card')}
          </Button>
        )}
        {can('cantToday') && (
          <Button variant="soft" {...commands.button('cantToday')} onPress={() => onCant(turn.id)}>
            {t('week.cant')}
          </Button>
        )}
        {can('undoDone') && (
          <Button variant="soft" {...commands.button('undoDone')} onPress={() => act('undoDone')}>
            {t('common.undo')}
          </Button>
        )}
        {thanked ? (
          <Button variant="warm" isDisabled>
            <Icon name="thanks" />
            {t('week.thanked')}
          </Button>
        ) : (
          can('sendThanks') && (
            <Button
              variant="warm"
              {...commands.button('sendThanks')}
              onPress={async () => setThanked(await commands.run('sendThanks', turn.id))}
            >
              <Icon name="thanks" />
              {t('week.thank')}
            </Button>
          )
        )}
      </div>
      <ErrorLine error={commands.error} />
    </Panel>
  );
}
