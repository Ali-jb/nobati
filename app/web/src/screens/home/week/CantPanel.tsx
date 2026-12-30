// "I can't today" is fine (SCREEN-21).
import { t } from '../../../text';
import { Button } from '../../../ui/Button';
import { Panel } from '../../../ui/Panel';
import { ErrorLine, useTurnCommands } from './useTurnCommands';

export function CantPanel({ turn, onClose }: { turn: string; onClose: () => void }) {
  const commands = useTurnCommands();
  return (
    <Panel title={t('cant.title')} isOpen onClose={onClose} about={turn}>
      <p>{t('cant.text')}</p>
      <div className="one">
        <Button
          {...commands.button('cantToday')}
          onPress={async () => {
            if (await commands.run('cantToday', turn)) onClose();
          }}
        >
          {t('cant.ask')}
        </Button>
        <Button variant="soft" onPress={onClose}>
          {t('cant.never_mind')}
        </Button>
      </div>
      <ErrorLine error={commands.error} />
    </Panel>
  );
}
