// SCREEN-9: two questions, then the ready-made list.
import { useState } from 'react';
import { ChoreList } from './ChoreList';
import { ChoreQuestions } from './ChoreQuestions';
import type { ScreenProps } from './index';

export function ChoresScreen(props: ScreenProps) {
  const { view, onBack } = props;
  const [asking, setAsking] = useState(false);
  // The list can only be replaced while it is not finished (CHORE-4).
  const canAsk = view.step === 'chores';
  if (canAsk && (asking || view.chores.length === 0)) {
    return <ChoreQuestions onBack={onBack} onAnswered={() => setAsking(false)} />;
  }
  return <ChoreList {...props} onBack={canAsk ? () => setAsking(true) : onBack} />;
}
