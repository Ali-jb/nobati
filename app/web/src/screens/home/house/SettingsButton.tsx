import { useState } from 'react';
import { Button } from 'react-aria-components';
import { t } from '../../../text';
import { Icon } from '../../../ui/Icon';
import { SettingsPanel } from '../../settings';

/** The way into settings, in the head of a tab. */
export function SettingsButton() {
  const [isOpen, setOpen] = useState(false);
  return (
    <>
      <Button className="close" aria-label={t('chores.settings')} onPress={() => setOpen(true)}>
        <Icon name="settings" />
      </Button>
      <SettingsPanel isOpen={isOpen} onOpenChange={setOpen} />
    </>
  );
}
