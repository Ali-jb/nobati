import { Label, Radio, RadioGroup } from 'react-aria-components';
import { t } from '../text';
import { ChoreIcon } from '../ui/Icon';

/** CHORE-2 */
const ICONS = [
  'dishes',
  'cooking',
  'toilet',
  'vacuuming',
  'trash',
  'groceries',
  'kitchen',
  'dusting',
  'ironing',
  'laundry',
  'other',
] as const;

export function IconField({ value, onChange }: { value: string; onChange: (icon: string) => void }) {
  return (
    <RadioGroup className="days" value={value} onChange={onChange}>
      <Label className="legend">{t('chore.icon')}</Label>
      <div className="wrap">
        {ICONS.map((icon) => (
          // Read as the ready-made chore it stands for (CHORE-4).
          <Radio
            key={icon}
            value={icon}
            aria-label={icon === 'other' ? t('chore.icon_other') : t(`ready.chores.${icon}`)}
          >
            <ChoreIcon icon={icon} />
          </Radio>
        ))}
      </div>
    </RadioGroup>
  );
}
