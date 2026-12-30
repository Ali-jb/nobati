// SCREEN-25 and SCREEN-26: how far the next item is, and who chooses it.
import type { View } from '../../../gen/api';
import { t } from '../../../text';
import { Button } from '../../../ui/Button';

function headline({ room }: View): string {
  if (room.complete) return t('room.complete');
  if (!room.next) return t('room.paused');
  return t('room.left', { n: room.goal - room.bar, item: t(`room.${room.next as 'rug'}`) });
}

export function Progress({ view, onChoose }: { view: View; onChoose: () => void }) {
  const { room } = view;
  const chooser = room.next ? view.house.members.find((member) => member.id === room.chooser) : undefined;
  return (
    <div className="card progress over">
      <p>
        <b>{headline(view)}</b>
        {room.next && <small>{t('room.numbers', { n: room.bar })}</small>}
      </p>
      {room.next && (
        <div className="bar" aria-hidden="true">
          <i style={{ width: `${(room.bar / room.goal) * 100}%` }} />
        </div>
      )}
      {chooser &&
        (chooser.id === view.me.id ? (
          <div className="one">
            <Button onPress={onChoose}>{t('room.choose')}</Button>
          </div>
        ) : (
          <small className="gap">{t('room.chooser', { name: chooser.name })}</small>
        ))}
    </div>
  );
}
