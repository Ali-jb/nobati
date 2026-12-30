// "Chores" (SCREEN-29 to SCREEN-31, SCREEN-34).
import { useState } from 'react';
import { useView } from '../../data/view';
import type { View } from '../../gen/api';
import { ChangePanel } from '../../panels/ChangePanel';
import { ChorePanel } from '../../panels/ChorePanel';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { Cat } from '../../ui/Cat';
import { Icon } from '../../ui/Icon';
import { AgreeScreen } from '../setup';
import { ChoreRows } from './chores/ChoreRows';
import { Frame } from './Frame';
import { SettingsButton } from './house/SettingsButton';

export function Chores() {
  const { view } = useView();
  // Another person in a sample house starts fresh.
  return view ? <ChoresOf key={view.me.id} view={view} /> : null;
}

type Open = { panel: 'add' } | { panel: 'chore' | 'change'; id: string } | { panel: 'move_in' } | null;

function ChoresOf({ view }: { view: View }) {
  const [open, setOpen] = useState<Open>(null);
  const [suggested, setSuggested] = useState(false);
  const close = () => setOpen(null);
  const show = (next: Open) => {
    setSuggested(false);
    setOpen(next);
  };

  if (open?.panel === 'move_in' && view.draft) return <AgreeScreen view={view} onBack={close} />;

  const chore = open?.panel === 'chore' ? view.chores.find((one) => one.id === open.id) : undefined;
  const change = open?.panel === 'change' ? view.changes.find((one) => one.id === open.id) : undefined;

  return (
    <Frame
      top={
        <header className="page-head">
          <h1>{t('chores.title')}</h1>
          <SettingsButton />
        </header>
      }
      foot={
        <Button onPress={() => show({ panel: 'add' })}>
          <Icon name="add" />
          {t('chores.add')}
        </Button>
      }
    >
      {suggested && (
        <div className="suggested" role="status">
          <Cat name={view.house.cat}>
            <p>{t('chore.suggested')}</p>
          </Cat>
        </div>
      )}
      <ChoreRows
        view={view}
        onChore={(id) => show({ panel: 'chore', id })}
        onChange={(id) => show({ panel: 'change', id })}
        onMoveIn={() => show({ panel: 'move_in' })}
      />
      {(open?.panel === 'add' || chore) && (
        <ChorePanel
          key={chore?.id ?? 'new'}
          chore={chore ?? null}
          living={view.house.living}
          onClose={close}
          onSuggested={() => setSuggested(true)}
        />
      )}
      {change && <ChangePanel key={change.id} view={view} change={change} onClose={close} />}
    </Frame>
  );
}
