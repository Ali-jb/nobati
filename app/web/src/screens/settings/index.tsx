// SCREEN-32: settings. Only one panel is open at a time, so the smaller questions take its place.
import { useState } from 'react';
import { useView } from '../../data/view';
import type { View } from '../../gen/api';
import { PlanPanel } from '../../panels/PlanPanel';
import { t } from '../../text';
import { Panel } from '../../ui/Panel';
import { CardsForm } from './CardsForm';
import { LeaveQuestion, RemoveQuestion } from './Leaving';
import { Main } from './Main';

export interface SettingsPanelProps {
  isOpen: boolean;
  onOpenChange: (open: boolean) => void;
}

export type Part = 'main' | 'cards' | 'remove' | 'leave' | 'plan';

const TITLES = {
  main: 'settings.title',
  cards: 'settings.cards',
  remove: 'settings.remove_member',
  leave: 'settings.leave',
} as const;

function Settings({ view, onClose }: { view: View; onClose: () => void }) {
  const [part, setPart] = useState<Part>('main');
  const back = () => setPart('main');

  if (part === 'plan') return <PlanPanel isOpen onOpenChange={back} />;
  return (
    // A panel of its own for each part, so that each one starts at its top.
    <Panel key={part} title={t(TITLES[part])} isOpen onClose={part === 'main' ? onClose : back}>
      {part === 'main' && <Main view={view} onOpen={setPart} />}
      {part === 'cards' && <CardsForm cards={view.cards} onDone={back} />}
      {part === 'remove' && <RemoveQuestion view={view} onDone={back} />}
      {part === 'leave' && <LeaveQuestion />}
    </Panel>
  );
}

export function SettingsPanel({ isOpen, onOpenChange }: SettingsPanelProps) {
  const { view } = useView();
  return isOpen && view ? <Settings view={view} onClose={() => onOpenChange(false)} /> : null;
}
