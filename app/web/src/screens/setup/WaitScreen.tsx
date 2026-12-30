// SCREEN-14
import { peopleText, t } from '../../text';
import { Cat } from '../../ui/Cat';
import { EveryoneButton } from './EveryoneButton';
import { Frame } from './Frame';
import type { ScreenProps } from './index';

export function WaitScreen({ view, onBack }: ScreenProps) {
  const { house, me, setup } = view;
  const finished = peopleText('wait.finished', setup?.finished ?? [], house.members, me.id);
  const isOpen = !house.living && !house.everyone_is_here;
  return (
    <Frame step={5} onBack={onBack} center foot={isOpen && <EveryoneButton view={view} />}>
      <Cat mood="sleep">
        <h1>{t('wait.title')}</h1>
        <p>{t(me.status === 'arriving' ? 'wait.arriving' : 'wait.text')}</p>
        {finished && <p className="gap">{finished}</p>}
      </Cat>
    </Frame>
  );
}
