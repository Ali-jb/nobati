// SCREEN-10
import { useState } from 'react';
import { useCommand } from '../../data/command';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';
import { Icon } from '../../ui/Icon';
import { Frame } from './Frame';
import type { ScreenProps } from './index';
import { Avatar } from './parts';

/** The phone's own sharing, or else a copy of the link. */
function ShareLink({ link }: { link: string }) {
  const [copied, setCopied] = useState(false);
  const share = async () => {
    try {
      if (navigator.share) await navigator.share({ url: link });
      else {
        await navigator.clipboard.writeText(link);
        setCopied(true);
      }
    } catch {
      // Sharing was cancelled or is blocked; the link stays on screen.
    }
  };
  return (
    <div className="card stack">
      <p className="link" dir="ltr">
        {link}
      </p>
      <Button variant="soft" onPress={() => void share()}>
        <Icon name="invite" />
        {t('invite.share')}
      </Button>
      <p role="status">{copied && t('invite.copied')}</p>
    </div>
  );
}

export function InviteScreen({ view, onBack, onDone }: ScreenProps) {
  const everyone = useCommand('everyoneIsHere');
  const { invite_code, members } = view.house;
  return (
    <Frame
      step={2}
      onBack={onBack}
      foot={
        <>
          <ErrorLine error={everyone.error} />
          <Button
            {...everyone.button}
            isDisabled={everyone.button.isDisabled || members.length < 2}
            onPress={async () => (await everyone.send({})) && onDone()}
          >
            {t('invite.everyone')}
          </Button>
        </>
      }
    >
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
