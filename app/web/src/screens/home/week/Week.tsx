// "This week" (SCREEN-17 to SCREEN-24).
import wordmark from '@design/assets/logos/wordmark-white.svg';
import { useCallback, useState } from 'react';
import { useView } from '../../../data/view';
import type { View } from '../../../gen/api';
import { date, t } from '../../../text';
import { Room } from '../../../ui/Room';
import { Frame } from '../Frame';
import { CantPanel } from './CantPanel';
import { CardsPanel } from './CardsPanel';
import { NewsMessage, Reminder } from './CatMessages';
import { pickCard } from './pick';
import { TurnList } from './TurnList';
import { TurnPanel } from './TurnPanel';
import { useTurnCommands } from './useTurnCommands';
import { WeekCard } from './WeekCard';

export function Week() {
  const { view } = useView();
  // Another person in a sample house starts fresh.
  return view ? <WeekOf key={view.me.id} view={view} /> : null;
}

type Open = { panel: 'turn' | 'cant' | 'cards'; turn: string };

function WeekOf({ view }: { view: View }) {
  const commands = useTurnCommands();
  const [justDone, setJustDone] = useState<string | null>(null);
  const [open, setOpen] = useState<Open | null>(null);
  const close = () => setOpen(null);
  const forget = useCallback(() => setJustDone(null), []);

  const done = async (turn: string) => {
    close();
    setJustDone(turn);
    if (!(await commands.run('markDone', turn))) setJustDone(null);
  };
  const cant = (turn: string) => setOpen({ panel: 'cant', turn });
  const draw = (turn: string) => setOpen({ panel: 'cards', turn });

  const picked = pickCard(view.turns, justDone);
  const rest = view.turns.filter((turn) => turn.id !== picked.turn?.id);
  const opened = open && view.turns.find((turn) => turn.id === open.turn);

  return (
    <Frame
      top={
        <>
          <header className="on-room">
            <img src={wordmark} alt={t('common.app')} />
            <span>{date(view.time.today)}</span>
          </header>
          <Room items={view.room.items} />
        </>
      }
    >
      <WeekCard
        view={view}
        picked={picked}
        commands={commands}
        onDone={done}
        onThanksOver={forget}
        onCant={cant}
        onDraw={draw}
      />
      <Reminder view={view} />
      <NewsMessage view={view} />
      <TurnList view={view} turns={rest} onOpen={(turn) => setOpen({ panel: 'turn', turn })} />
      {opened && open.panel === 'turn' && (
        <TurnPanel
          key={opened.id}
          view={view}
          turn={opened}
          onClose={close}
          onDone={done}
          onCant={cant}
          onDraw={draw}
        />
      )}
      {opened && open.panel === 'cant' && <CantPanel turn={opened.id} onClose={close} />}
      {opened && open.panel === 'cards' && <CardsPanel turn={opened} onClose={close} />}
    </Frame>
  );
}
