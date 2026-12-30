// SCREEN-13
import { useState } from 'react';
import { Button as AriaButton } from 'react-aria-components';
import { useCommand } from '../../data/command';
import type { Chore } from '../../gen/api';
import { number, t } from '../../text';
import { Button } from '../../ui/Button';
import { Choice } from '../../ui/Choice';
import { ErrorLine } from '../../ui/ErrorLine';
import { ChoreIcon, Icon } from '../../ui/Icon';
import { Frame } from './Frame';
import type { ScreenProps } from './index';
import { rated } from './steps';

type Rating = NonNullable<Chore['my_rating']>;

function Dots({ chores, now, onGo }: { chores: Chore[]; now: string; onGo: (id: string) => void }) {
  return (
    <ul className="dots">
      {chores.map((chore) => {
        const state = chore.id === now ? 'now' : chore.my_rating ? 'ok' : undefined;
        return (
          <li key={chore.id} className={state}>
            <AriaButton
              aria-label={chore.name}
              aria-current={chore.id === now ? 'step' : undefined}
              onPress={() => onGo(chore.id)}
            >
              <ChoreIcon icon={chore.icon} />
            </AriaButton>
          </li>
        );
      })}
    </ul>
  );
}

export function RateScreen({ view, onBack, onDone }: ScreenProps) {
  const chores = rated(view);
  // Until something is touched it is the first unrated chore, also when a newer view arrives.
  const [current, setCurrent] = useState<string>();
  const [picked, setPicked] = useState<Record<string, Rating>>({});
  const rate = useCommand('rate');
  const chore = chores.find((c) => c.id === current) ?? chores.find((c) => c.my_rating === null) ?? chores[0];
  if (!chore)
    return (
      <Frame step={4} onBack={onBack}>
        {null}
      </Frame>
    );

  const value = picked[chore.id] ?? chore.my_rating;
  const at = chores.indexOf(chore);
  // The chores after this one come first, then the ones skipped before it.
  const next = [...chores.slice(at + 1), ...chores.slice(0, at)].find((c) => c.my_rating === null);

  const send = async () => {
    if (!value || !(await rate.send({ chore: chore.id, value }))) return;
    if (next) setCurrent(next.id);
    else onDone();
  };
  const go = (id: string) => {
    rate.reset();
    setCurrent(id);
  };

  return (
    <Frame
      step={4}
      onBack={onBack}
      foot={
        <>
          <ErrorLine error={rate.error} />
          <Button {...rate.button} isDisabled={rate.button.isDisabled || !value} onPress={() => void send()}>
            {t(next ? 'rate.next' : 'rate.finish')}
          </Button>
        </>
      }
    >
      <h1>{t('rate.title')}</h1>
      <p className="priv">
        <Icon name="private" />
        {t('rate.private')}
      </p>
      <div className="card center gap" data-about={chore.id}>
        <i className="ico large">
          <span className="big">
            <ChoreIcon icon={chore.icon} />
          </span>
        </i>
        <h2>{chore.name}</h2>
        <p>{t('chore.times_a_week', { n: chore.days.length })}</p>
        <div className="gap">
          <Choice
            key={chore.id}
            variant="rate"
            label={t('rate.title')}
            hideLabel
            options={([1, 2, 3, 4, 5] as const).map((n) => ({ value: `${n}`, label: number(n) }))}
            value={value ? `${value}` : null}
            onChange={(v) => {
              setCurrent(chore.id);
              setPicked({ ...picked, [chore.id]: Number(v) as Rating });
            }}
            ends={[t('rate.easy'), t('rate.hate')]}
          />
        </div>
      </div>
      <Dots chores={chores} now={chore.id} onGo={go} />
    </Frame>
  );
}
