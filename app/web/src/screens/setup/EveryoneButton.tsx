// SCREEN-10 and 14: nobody else is coming. It needs two people, and says so until then.
import { useCommand } from '../../data/command';
import type { View } from '../../gen/api';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';

export function EveryoneButton({ view, onDone }: { view: View; onDone?: () => void }) {
  const everyone = useCommand('everyoneIsHere');
  const isAlone = view.house.members.length < 2;
  return (
    <>
      {isAlone && <p className="center">{t('invite.alone')}</p>}
      <ErrorLine error={everyone.error} />
      <Button
        {...everyone.button}
        isDisabled={everyone.button.isDisabled || isAlone}
        onPress={async () => {
          if (await everyone.send({})) onDone?.();
        }}
      >
        {t('invite.everyone')}
      </Button>
    </>
  );
}
