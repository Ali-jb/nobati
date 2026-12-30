// "Our house" (SCREEN-25 to SCREEN-27).
import { useState } from 'react';
import { useView } from '../../data/view';
import type { View } from '../../gen/api';
import { PlanPanel } from '../../panels/PlanPanel';
import { Room } from '../../ui/Room';
import { Frame } from './Frame';
import { ChooseItemPanel } from './house/ChooseItemPanel';
import { Progress } from './house/Progress';
import { Recap } from './house/Recap';
import { SettingsButton } from './house/SettingsButton';

export function House() {
  const { view } = useView();
  // Another person in a sample house starts fresh.
  return view ? <HouseOf key={view.me.id} view={view} /> : null;
}

function HouseOf({ view }: { view: View }) {
  const [panel, setPanel] = useState<'choose' | 'plan' | null>(null);
  const close = () => setPanel(null);

  return (
    <Frame
      top={
        <>
          <header className="on-room">
            <h1>{view.house.name}</h1>
            <SettingsButton />
          </header>
          <Room items={view.room.items} next={view.room.next} />
        </>
      }
    >
      <Progress view={view} onChoose={() => setPanel('choose')} />
      <Recap view={view} />
      {panel === 'choose' && (
        <ChooseItemPanel view={view} onClose={close} onNeedsPlus={() => setPanel('plan')} />
      )}
      <PlanPanel isOpen={panel === 'plan'} onOpenChange={(open) => !open && close()} />
    </Frame>
  );
}
