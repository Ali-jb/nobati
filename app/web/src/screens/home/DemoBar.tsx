// The controls of a sample house. They sit outside the app and look unlike it (SCREEN-35).
import { useId } from 'react';
import { Button } from 'react-aria-components';
import { useNavigate } from 'react-router';
import { useCommand } from '../../data/command';
import { useView } from '../../data/view';
import { t } from '../../text';
import './home.css';

export function DemoBar() {
  const { view } = useView();
  const navigate = useNavigate();
  const label = useId();
  const actAs = useCommand('actAs');
  const skipDay = useCommand('skipDay');
  const skipWeek = useCommand('skipWeek');
  const restart = useCommand('restartDemo');
  if (!view?.demo) return null;
  const error = actAs.error ?? skipDay.error ?? skipWeek.error ?? restart.error;
  return (
    <aside className="demo" aria-labelledby={label}>
      <p>
        <b id={label}>{t('demo.label')}</b>
        <span>{t('demo.act_as', { name: view.me.name })}</span>
      </p>
      <div className="wrap">
        {view.house.members.map((member) => (
          <Button
            key={member.id}
            isDisabled={actAs.button.isDisabled}
            aria-pressed={member.id === view.me.id}
            onPress={() => actAs.send({ member: member.id })}
          >
            {member.name}
          </Button>
        ))}
      </div>
      <div className="wrap">
        <Button isDisabled={skipDay.button.isDisabled} onPress={() => skipDay.send({})}>
          {t('demo.next_day')}
        </Button>
        <Button isDisabled={skipWeek.button.isDisabled} onPress={() => skipWeek.send({})}>
          {t('demo.next_week')}
        </Button>
        {(['story', 'running'] as const).map((start) => (
          <Button key={start} isDisabled={restart.button.isDisabled} onPress={() => restart.send({ start })}>
            {t(`demo.restart_${start}`)}
          </Button>
        ))}
        <Button onPress={() => navigate('/create')}>{t('demo.leave')}</Button>
      </div>
      {error && <p role="alert">{error}</p>}
    </aside>
  );
}
