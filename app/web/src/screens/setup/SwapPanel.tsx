// SCREEN-16
import { useState } from 'react';
import { useCommand } from '../../data/command';
import type { Chore, View } from '../../gen/api';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { Choice } from '../../ui/Choice';
import { ErrorLine } from '../../ui/ErrorLine';
import { Panel } from '../../ui/Panel';

export function SwapPanel({ view, onClose }: { view: View; onClose: () => void }) {
  const [first, setFirst] = useState<string | null>(null);
  const [second, setSecond] = useState<string | null>(null);
  const swap = useCommand('swapDraft');
  const owners = view.draft?.owners ?? {};
  const split = view.chores.filter((chore) => owners[chore.id]);
  const option = (chore: Chore) => ({
    value: chore.id,
    label: chore.name,
    hint: view.house.members.find((member) => member.id === owners[chore.id])?.name,
    about: chore.id,
  });

  return (
    <Panel title={t('agree.swap_title')} isOpen onClose={onClose}>
      <Choice
        label={t('agree.swap_first')}
        options={split.map(option)}
        value={first}
        onChange={(id) => {
          setFirst(id);
          setSecond(null);
        }}
      />
      {first && (
        <Choice
          label={t('agree.swap_second')}
          options={split.filter((chore) => owners[chore.id] !== owners[first]).map(option)}
          value={second}
          onChange={setSecond}
        />
      )}
      <div className="stack">
        <ErrorLine error={swap.error} />
        <Button
          {...swap.button}
          isDisabled={swap.button.isDisabled || !first || !second}
          onPress={async () => {
            if (first && second && (await swap.send({ a: first, b: second }))) onClose();
          }}
        >
          {t('agree.swap_submit')}
        </Button>
      </div>
    </Panel>
  );
}
