// SCREEN-12
import { useCommand } from '../../data/command';
import { percent, t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';
import { Frame } from './Frame';
import type { ScreenProps } from './index';
import { Gauge } from './parts';

export function TotalScreen({ view, onBack, onDone, isAgain }: ScreenProps) {
  const seen = useCommand('seenTotal');
  const total = view.setup?.total ?? 0;
  // One house for every started 100%.
  const houses = Array.from({ length: Math.ceil(total / 100) }, (_, i) => Math.min(100, total - i * 100));
  const kind = total > 100 ? 'over' : 'under';
  return (
    <Frame
      step={3}
      onBack={onBack}
      night
      center
      foot={
        <>
          <div>
            <h1>{t(`total.${kind}`)}</h1>
            <p>{t(`total.${kind}_text`)}</p>
          </div>
          <ErrorLine error={seen.error} />
          <Button {...seen.button} onPress={async () => (isAgain || (await seen.send({}))) && onDone()}>
            {t('total.submit')}
          </Button>
        </>
      }
    >
      <p>{t('total.label', { n: view.setup?.total_people ?? 0 })}</p>
      <p className="number">{percent(total)}</p>
      <div className="houses gap">
        {houses.map((share, i) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: the houses have no identity of their own
          <div key={i}>
            <Gauge share={share / 100} />
            <p>{percent(share)}</p>
          </div>
        ))}
      </div>
    </Frame>
  );
}
