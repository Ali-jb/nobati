// SCREEN-14
import { useCommand } from '../../data/command';
import { peopleText, t } from '../../text';
import { Button } from '../../ui/Button';
import { Cat } from '../../ui/Cat';
import { ErrorLine } from '../../ui/ErrorLine';
import { Frame } from './Frame';
import type { ScreenProps } from './index';

export function WaitScreen({ view, onBack }: ScreenProps) {
  const everyone = useCommand('everyoneIsHere');
  const { house, me, setup } = view;
  const finished = peopleText('wait.finished', setup?.finished ?? [], house.members, me.id);
  const isOpen = !house.living && !house.everyone_is_here;
  return (
    <Frame
      step={5}
      onBack={onBack}
      center
      foot={
        isOpen && (
          <>
            <ErrorLine error={everyone.error} />
            <Button
              {...everyone.button}
              isDisabled={everyone.button.isDisabled || house.members.length < 2}
              onPress={() => void everyone.send({})}
            >
              {t('invite.everyone')}
            </Button>
          </>
        )
      }
    >
      <Cat mood="sleep">
        <h1>{t('wait.title')}</h1>
        <p>{t(me.status === 'arriving' ? 'wait.arriving' : 'wait.text')}</p>
        {finished && <p className="gap">{finished}</p>}
      </Cat>
    </Frame>
  );
}
