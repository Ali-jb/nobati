import { Label, Radio, RadioGroup } from 'react-aria-components';

export interface Option<T extends string> {
  value: T;
  label: string;
  hint?: string;
  about?: string;
}

interface Props<T extends string> {
  label: string;
  options: readonly Option<T>[];
  /** null: nothing chosen yet. */
  value: T | null;
  onChange: (value: T) => void;
  /** rate: the five numbered circles, with words at both ends. */
  variant?: 'list' | 'rate';
  ends?: [string, string];
  hideLabel?: boolean;
  about?: string;
}

export function Choice<T extends string>(props: Props<T>) {
  const { label, options, value, onChange, variant = 'list', ends, hideLabel, about } = props;
  return (
    <RadioGroup
      className={variant === 'rate' ? 'rate' : 'choice'}
      value={value}
      onChange={(next) => onChange(next as T)}
      data-about={about}
    >
      <Label className={hideLabel ? 'sr' : 'legend'}>{label}</Label>
      <div>
        {options.map((option) => (
          <Radio key={option.value} value={option.value} data-about={option.about}>
            <span className="face">
              {variant === 'list' ? <b>{option.label}</b> : option.label}
              {option.hint && <small>{option.hint}</small>}
            </span>
          </Radio>
        ))}
      </div>
      {ends && (
        <p>
          <small>{ends[0]}</small>
          <small>{ends[1]}</small>
        </p>
      )}
    </RadioGroup>
  );
}
