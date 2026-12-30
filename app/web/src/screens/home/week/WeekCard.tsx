// The one card below the room (SCREEN-18 to SCREEN-21).
import { type ReactNode, useEffect, useId } from 'react';
import type { Turn, View } from '../../../gen/api';
import { t, weekday } from '../../../text';
import { Button } from '../../../ui/Button';
import { Cat } from '../../../ui/Cat';
import type { Picked } from './pick';
import { ErrorLine, type TurnCommands } from './useTurnCommands';

interface Props {
  view: View;
  picked: Picked;
  commands: TurnCommands;
  onDone: (turn: string) => void;
  onThanksOver: () => void;
  onCant: (turn: string) => void;
  onDraw: (turn: string) => void;
}

export function WeekCard(props: Props) {
  const { picked, commands } = props;
  return (
    <>
      <Body {...props} key={`${picked.kind} ${picked.turn?.id}`} />
      <ErrorLine error={commands.error} />
    </>
  );
}

function Body({ view, picked, commands, onDone, onThanksOver, onCant, onDraw }: Props) {
  if (picked.kind === 'nothing') {
    return (
      <section className="card over">
        <Cat mood="sleep">
          <p>{t('week.nothing')}</p>
        </Cat>
      </section>
    );
  }
  const { turn } = picked;
  if (picked.kind === 'thanks') {
    return <Thanks turn={turn} commands={commands} onOver={onThanksOver} />;
  }
  const done = (label: string, variant: 'brick' | 'soft') =>
    turn.can.includes('markDone') && (
      <Button variant={variant} {...commands.button('markDone')} onPress={() => onDone(turn.id)}>
        {label}
      </Button>
    );

  if (picked.kind === 'offer') {
    return (
      <Card turn={turn} title={t('week.offer_title')}>
        <h1 className="display">{turn.name}</h1>
        <div className="one">
          <Button {...commands.button('takeTurn')} onPress={() => commands.run('takeTurn', turn.id)}>
            {t('week.take')}
          </Button>
        </div>
      </Card>
    );
  }

  if (picked.kind === 'today') {
    const hour = Number(view.time.now.slice(11, 13));
    // The house day runs past midnight (BASE-1), so the small hours are still "tonight".
    const key = hour >= 17 || hour < 4 ? 'week.your_turn_tonight' : 'week.your_turn_today';
    const cant = turn.can.includes('cantToday');
    return (
      <Card turn={turn} title={t(key, { name: view.me.name })}>
        <h1 className="display">{turn.name}</h1>
        {turn.state === 'offered' && <p>{t('week.asked')}</p>}
        <div className={cant ? 'two' : 'one'}>
          {done(t('week.done'), 'brick')}
          {cant && (
            <Button variant="soft" {...commands.button('cantToday')} onPress={() => onCant(turn.id)}>
              {t('week.cant')}
            </Button>
          )}
        </div>
      </Card>
    );
  }

  const title = t('week.open_title', { chore: turn.name, day: weekday(turn.date) });
  const draw = turn.can.includes('drawCard');
  const finish = turn.can.includes('finishCard');
  return (
    <Card turn={turn} title={<h1 className="open-title">{title}</h1>}>
      <p>{turn.card ? t('week.your_card', { card: turn.card }) : t('week.open_text')}</p>
      <div className={draw || finish ? 'two' : 'one'}>
        {finish && (
          <Button {...commands.button('finishCard')} onPress={() => commands.run('finishCard', turn.id)}>
            {t('week.card_done')}
          </Button>
        )}
        {done(t('week.do_late'), finish ? 'soft' : 'brick')}
        {draw && (
          <Button variant="soft" {...commands.button('drawCard')} onPress={() => onDraw(turn.id)}>
            {t('week.draw_card')}
          </Button>
        )}
      </div>
    </Card>
  );
}

function Card({ turn, title, children }: { turn: Turn; title: ReactNode; children: ReactNode }) {
  const id = useId();
  return (
    <section className="card over" aria-labelledby={id} data-about={turn.id}>
      <div id={id}>{typeof title === 'string' ? <p>{title}</p> : title}</div>
      {children}
    </section>
  );
}

/** Thanks and a way back, for ten seconds (SCREEN-20). */
function Thanks({ turn, commands, onOver }: { turn: Turn; commands: TurnCommands; onOver: () => void }) {
  useEffect(() => {
    const timer = setTimeout(onOver, 10_000);
    return () => clearTimeout(timer);
  }, [onOver]);
  return (
    <section className="card over" data-about={turn.id}>
      <Cat mood="happy">
        <h1>{t('week.done_thanks')}</h1>
        {turn.can.includes('undoDone') && (
          <Button
            variant="quiet"
            {...commands.button('undoDone')}
            onPress={async () => {
              if (await commands.run('undoDone', turn.id)) onOver();
            }}
          >
            {t('common.undo')}
          </Button>
        )}
      </Cat>
    </section>
  );
}
