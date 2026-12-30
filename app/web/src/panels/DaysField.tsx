import { Checkbox, CheckboxGroup, Label } from 'react-aria-components';
import type { Chore, Day } from '../gen/api';
import { t } from '../text';

const DAYS: Day[] = ['sat', 'sun', 'mon', 'tue', 'wed', 'thu', 'fri'];

interface Props {
  type: Chore['type'];
  value: Day[];
  onChange: (days: Day[]) => void;
}

/** A turn chore has one day, a split chore up to three (CHORE-1). */
export function DaysField({ type, value, onChange }: Props) {
  const change = (next: string[]) => {
    const days = type === 'turn' ? next.slice(-1) : next.slice(0, 3);
    onChange(DAYS.filter((day) => days.includes(day)));
  };
  return (
    <CheckboxGroup className="days" value={value} onChange={change}>
      <Label className="legend">{t('chore.days')}</Label>
      <div className="wrap">
        {DAYS.map((day) => (
          <Checkbox key={day} value={day}>
            {t(`days.${day}`)}
          </Checkbox>
        ))}
      </div>
    </CheckboxGroup>
  );
}
