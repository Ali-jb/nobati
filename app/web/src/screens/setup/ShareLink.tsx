import { useState } from 'react';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { Icon } from '../../ui/Icon';

/** The phone's own sharing, or else a copy of the link. */
export function ShareLink({ link }: { link: string }) {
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
