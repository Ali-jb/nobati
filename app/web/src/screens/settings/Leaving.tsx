// Removing someone and leaving both ask once more (SCREEN-32).
import { useState } from 'react';
import { useNavigate } from 'react-router';
import { useCommand } from '../../data/command';
import type { Member, View } from '../../gen/api';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';

export function RemoveQuestion({ view, onDone }: { view: View; onDone: () => void }) {
  const [chosen, setChosen] = useState<Member | null>(null);
  const propose = useCommand('proposeRemoval');

  if (!chosen) {
    return (
      <div className="stack">
        {view.house.members
          .filter((member) => member.id !== view.me.id)
          .map((member) => (
            <Button key={member.id} variant="soft" about={member.id} onPress={() => setChosen(member)}>
              {member.name}
            </Button>
          ))}
      </div>
    );
  }
  return (
    <div className="stack" data-about={chosen.id}>
      <p>
        <b>{chosen.name}</b>
      </p>
      <p>{t('settings.remove_confirm')}</p>
      <ErrorLine error={propose.error} />
      <Button
        {...propose.button}
        onPress={async () => (await propose.send({ member: chosen.id })) && onDone()}
      >
        {t('settings.remove_submit')}
      </Button>
    </div>
  );
}

export function LeaveQuestion() {
  const navigate = useNavigate();
  const leave = useCommand('leaveHouse');
  return (
    <div className="stack">
      <p>{t('settings.leave_confirm')}</p>
      <ErrorLine error={leave.error} />
      <Button {...leave.button} onPress={async () => (await leave.send({})) && navigate('/')}>
        {t('settings.leave_submit')}
      </Button>
    </div>
  );
}
