// SCREEN-26: the missing items, to choose the next one from.
import { Button } from 'react-aria-components';
import { useCommand } from '../../../data/command';
import type { View } from '../../../gen/api';
import { t } from '../../../text';
import { ErrorLine } from '../../../ui/ErrorLine';
import { Icon } from '../../../ui/Icon';
import { Panel } from '../../../ui/Panel';
import { Pill } from '../../../ui/Pill';

interface Props {
  view: View;
  onClose: () => void;
  onNeedsPlus: () => void;
}

export function ChooseItemPanel({ view, onClose, onNeedsPlus }: Props) {
  const choose = useCommand('chooseItem');
  const { missing, next } = view.room;

  return (
    <Panel title={t('room.choose')} isOpen onClose={onClose}>
      <ul className="list">
        {missing.map(({ item, needs }) => {
          const needsShelf = needs === 'shelf';
          const needsPlus = needs === 'plus';
          return (
            <li key={item} className="row" data-about={item}>
              <Button
                className="row-button"
                aria-current={item === next || undefined}
                isDisabled={needsShelf || choose.button.isDisabled}
                onPress={async () => {
                  if (needsPlus) return onNeedsPlus();
                  if (await choose.send({ item })) onClose();
                }}
              >
                <b className="row-text">{t(`room.${item as 'rug'}`)}</b>
                {needsShelf && <Pill>{t('room.needs_shelf')}</Pill>}
                {needsPlus && <Pill>{t('room.needs_plus')}</Pill>}
                {item === next && <Icon name="done" />}
              </Button>
            </li>
          );
        })}
      </ul>
      <ErrorLine error={choose.error} />
    </Panel>
  );
}
