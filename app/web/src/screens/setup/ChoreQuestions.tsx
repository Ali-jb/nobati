import { useState } from 'react';
import { useCommand } from '../../data/command';
import { t } from '../../text';
import { Choice } from '../../ui/Choice';
import { ErrorLine } from '../../ui/ErrorLine';
import { Frame } from './Frame';

type Template = 'roommates' | 'couple';
type Eat = 'yes' | 'no';

export function ChoreQuestions({ onBack, onAnswered }: { onBack?: () => void; onAnswered: () => void }) {
  const [template, setTemplate] = useState<Template | null>(null);
  const [eat, setEat] = useState<Eat | null>(null);
  const start = useCommand('startChores');

  const answer = async (nextTemplate: Template | null, nextEat: Eat | null) => {
    setTemplate(nextTemplate);
    setEat(nextEat);
    if (!nextTemplate || !nextEat || start.button.isDisabled) return;
    if (await start.send({ template: nextTemplate, eat_together: nextEat === 'yes' })) onAnswered();
    // A chosen answer cannot be tapped again, so clear one to allow another try.
    else setEat(null);
  };

  return (
    <Frame step={2} onBack={onBack}>
      <h1>{t('chores.title')}</h1>
      <div className="stack">
        <Choice
          label={t('chores.template')}
          options={[
            { value: 'roommates', label: t('chores.template_roommates') },
            { value: 'couple', label: t('chores.template_couple') },
          ]}
          value={template}
          onChange={(next) => void answer(next, eat)}
        />
        <Choice
          label={t('chores.eat_together')}
          options={[
            { value: 'yes', label: t('chores.eat_yes') },
            { value: 'no', label: t('chores.eat_no') },
          ]}
          value={eat}
          onChange={(next) => void answer(template, next)}
        />
        <ErrorLine error={start.error} />
      </div>
    </Frame>
  );
}
