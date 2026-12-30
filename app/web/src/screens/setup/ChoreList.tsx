import { useState } from 'react';
import { Button as AriaButton } from 'react-aria-components';
import { useCommand } from '../../data/command';
import type { Chore } from '../../gen/api';
import { ChorePanel } from '../../panels/ChorePanel';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';
import { ChoreIcon, Icon } from '../../ui/Icon';
import { Frame } from './Frame';
import type { ScreenProps } from './index';

/** Who does it and how often. */
function summary(chore: Chore): string {
  const who = t(`chore.${chore.type}`);
  if (chore.type !== 'turn' && chore.type !== 'split') return who;
  return `${who}${t('common.comma')}${t('chore.times_a_week', { n: chore.days.length })}`;
}

export function ChoreList({ view, onBack, onDone }: ScreenProps) {
  const finish = useCommand('finishChores');
  // null: closed. 'new': adding. Otherwise the id of the chore being edited.
  const [open, setOpen] = useState<string | null>(null);
  const editing = view.chores.find((chore) => chore.id === open) ?? null;

  return (
    <Frame
      step={2}
      onBack={onBack}
      foot={
        <>
          <ErrorLine error={finish.error} />
          <Button {...finish.button} onPress={async () => (await finish.send({})) && onDone()}>
            {t('chores.continue')}
          </Button>
        </>
      }
    >
      <h1>{t('chores.title')}</h1>
      <ul className="list gap">
        {view.chores.map((chore) => (
          <li key={chore.id} className="row" data-about={chore.id}>
            <AriaButton className="row-button" onPress={() => setOpen(chore.id)}>
              <i className="ico">
                <ChoreIcon icon={chore.icon} />
              </i>
              <span className="row-text">
                <b>{chore.name}</b>
                <small>{summary(chore)}</small>
              </span>
              <span className="go">
                <Icon name="forward" />
              </span>
            </AriaButton>
          </li>
        ))}
      </ul>
      <div className="stack">
        <Button variant="soft" onMist onPress={() => setOpen('new')}>
          <Icon name="add" />
          {t('chores.add')}
        </Button>
      </div>
      {(open === 'new' || editing) && (
        <ChorePanel key={open} chore={editing} living={view.house.living} onClose={() => setOpen(null)} />
      )}
    </Frame>
  );
}
