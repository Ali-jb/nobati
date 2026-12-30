import { Button } from 'react-aria-components';
import { t } from '../text';
import { Icon } from './Icon';

/** The top of a setup screen: the back button and five steps (SCREEN-2). */
export function ProgressSteps({ step, onBack }: { step: 1 | 2 | 3 | 4 | 5; onBack?: () => void }) {
  return (
    <header className="steps">
      {onBack && (
        <Button className="close back" aria-label={t('common.back')} onPress={onBack}>
          <Icon name="forward" />
        </Button>
      )}
      <div className="track" role="img" aria-label={t('common.progress', { n: step })}>
        {[1, 2, 3, 4, 5].map((n) => (
          <i key={n} className={n <= step ? 'on' : undefined} />
        ))}
      </div>
    </header>
  );
}
