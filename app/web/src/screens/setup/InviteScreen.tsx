// SCREEN-10
import { t } from '../../text';
import { EveryoneButton } from './EveryoneButton';
import { Frame } from './Frame';
import type { ScreenProps } from './index';
import { Avatar } from './parts';
import { ShareLink } from './ShareLink';

export function InviteScreen({ view, onBack, onDone }: ScreenProps) {
  const { invite_code, members } = view.house;
  return (
    <Frame step={2} onBack={onBack} foot={<EveryoneButton view={view} onDone={onDone} />}>
      <h1>{t('invite.title')}</h1>
      <p>{t('invite.text')}</p>
      {invite_code && (
        <div className="stack">
          <ShareLink link={`${window.location.origin}/join/${invite_code}`} />
        </div>
      )}
      <ul className="list gap">
        {members.map((member) => (
          <li key={member.id} className="row" data-about={member.id}>
            <Avatar member={member} />
            <div>
              <b>{member.name}</b>
            </div>
          </li>
        ))}
      </ul>
    </Frame>
  );
}
