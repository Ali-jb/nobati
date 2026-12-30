// The start, join and setup screens (SCREEN-6 to 16).
import { useState } from 'react';
import { useNavigate, useParams } from 'react-router';
import { useView } from '../../data/view';
import type { View } from '../../gen/api';
import { AgreeScreen } from './AgreeScreen';
import { ChoresScreen } from './ChoresScreen';
import { CreateScreen } from './CreateScreen';
import { GuessScreen } from './GuessScreen';
import { InviteScreen } from './InviteScreen';
import { JoinScreen } from './JoinScreen';
import { RateScreen } from './RateScreen';
import { StartScreen } from './StartScreen';
import { previous, type Screen } from './steps';
import { TotalScreen } from './TotalScreen';
import { WaitScreen } from './WaitScreen';

/** For a move-in change the house is living, and the agree screen is opened from elsewhere (SCREEN-34). */
export { AgreeScreen };

export interface ScreenProps {
  view: View;
  onBack?: () => void;
  /** Leaves an earlier screen and returns to the step the view names. */
  onDone: () => void;
  /** An earlier screen, reached with back. */
  isAgain: boolean;
}

const SCREENS = {
  chores: ChoresScreen,
  invite: InviteScreen,
  guess: GuessScreen,
  total: TotalScreen,
  rate: RateScreen,
  wait: WaitScreen,
  agree: ({ view, onBack }: ScreenProps) => <AgreeScreen view={view} onBack={onBack} />,
};

export function Start() {
  const [creating, setCreating] = useState(false);
  if (creating) return <CreateScreen onBack={() => setCreating(false)} />;
  return <StartScreen onCreate={() => setCreating(true)} />;
}

/** The create screen on its own address, such as for someone leaving the sample house (SCREEN-35). */
export function Create() {
  const navigate = useNavigate();
  return <CreateScreen onBack={() => navigate('/')} onCreated={() => navigate('/', { replace: true })} />;
}

export function Join() {
  const { code = '' } = useParams();
  const navigate = useNavigate();
  const [creating, setCreating] = useState(false);
  if (creating) return <CreateScreen onBack={() => setCreating(false)} />;
  return <JoinScreen code={code} onBack={() => navigate('/')} onCreate={() => setCreating(true)} />;
}

export function Setup() {
  const { view } = useView();
  // The earlier screen being looked at; it is forgotten as soon as the step changes.
  const [back, setBack] = useState<{ from: Screen; to: Screen } | null>(null);
  if (!view || view.step === 'home') return null;
  const step = view.step;
  if (back && back.from !== step) setBack(null);
  const screen = back?.from === step ? back.to : step;
  const before = previous(screen, view);
  const Shown = SCREENS[screen];
  return (
    <Shown
      key={screen}
      view={view}
      onBack={before ? () => setBack({ from: step, to: before }) : undefined}
      onDone={() => setBack(null)}
      isAgain={screen !== step}
    />
  );
}
