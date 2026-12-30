// Three cards face down; the one I tap shows what the server drew (SCREEN-24).
import { Button as AriaButton } from 'react-aria-components';
import type { Turn } from '../../../gen/api';
import { t } from '../../../text';
import { Button } from '../../../ui/Button';
import { Panel } from '../../../ui/Panel';
import { ErrorLine, useTurnCommands } from './useTurnCommands';

export function CardsPanel({ turn, onClose }: { turn: Turn; onClose: () => void }) {
  const commands = useTurnCommands();
  return (
    <Panel title={t('cards.title')} isOpen onClose={onClose} about={turn.id}>
      <p>{t('cards.text')}</p>
      {turn.card ? (
        <>
          <div className="cards cards-chosen" role="status">
            <div className="front">{turn.card}</div>
          </div>
          {turn.can.includes('finishCard') && (
            <div className="one">
              <Button
                variant="soft"
                {...commands.button('finishCard')}
                onPress={async () => {
                  if (await commands.run('finishCard', turn.id)) onClose();
                }}
              >
                {t('week.card_done')}
              </Button>
            </div>
          )}
        </>
      ) : (
        <div className="cards after-card">
          {[1, 2, 3].map((n) => (
            <AriaButton
              key={n}
              className="back"
              aria-label={t('cards.face_down', { n })}
              isDisabled={commands.button('drawCard').isDisabled}
              onPress={() => commands.run('drawCard', turn.id)}
            />
          ))}
        </div>
      )}
      <ErrorLine error={commands.error} />
    </Panel>
  );
}
