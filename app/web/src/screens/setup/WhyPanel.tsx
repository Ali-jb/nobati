import { t } from '../../text';
import { Panel } from '../../ui/Panel';

export function WhyPanel({ onClose }: { onClose: () => void }) {
  return (
    <Panel title={t('agree.why')} isOpen onClose={onClose}>
      <p>{t('agree.why_text')}</p>
    </Panel>
  );
}
