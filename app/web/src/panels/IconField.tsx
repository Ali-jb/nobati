import { Label, Radio, RadioGroup } from 'react-aria-components';
import { number, t } from '../text';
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
];

export function IconField({ value, onChange }: { value: string; onChange: (icon: string) => void }) {
  return (
    <RadioGroup className="days" value={value} onChange={onChange}>
      <Label className="legend">{t('chore.icon')}</Label>
      <div className="wrap">
        {ICONS.map((icon, i) => (
          // The pictures have no names in the texts, so they are read as numbered shapes.
          <Radio key={icon} value={icon} aria-label={`${t('chore.icon')} ${number(i + 1)}`}>
            <ChoreIcon icon={icon} />
          </Radio>
        ))}
      </div>
    </RadioGroup>
  );
}
