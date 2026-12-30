// SCREEN-11
import { useState } from 'react';
import { useCommand } from '../../data/command';
import { percent, t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';
import { Icon } from '../../ui/Icon';
import { Slider } from '../../ui/Slider';
import { Frame } from './Frame';
import type { ScreenProps } from './index';
import { Gauge } from './parts';

export function GuessScreen({ view, onBack, onDone }: ScreenProps) {
  const [picked, setValue] = useState<number>();
  const value = picked ?? view.setup?.my_guess ?? 50;
  const guess = useCommand('guess');
  return (
    <Frame
      step={3}
      onBack={onBack}
      center
      foot={
        <>
          <ErrorLine error={guess.error} />
          <Button {...guess.button} onPress={async () => (await guess.send({ percent: value })) && onDone()}>
            {t('guess.submit')}
          </Button>
        </>
      }
    >
      <h1>{t('guess.title')}</h1>
      <p>{t('guess.text')}</p>
      <p className="priv mid">
        <Icon name="private" />
        {t(view.house.members.length === 2 ? 'guess.shared' : 'guess.private')}
      </p>
      <div className="one-house">
        <Gauge share={value / 100} />
      </div>
      <output className="number">{percent(value)}</output>
      <Slider
        label={t('guess.title')}
        value={value}
        onChange={setValue}
        valueText={percent}
        ends={[t('guess.none'), t('guess.all')]}
      />
    </Frame>
  );
}
