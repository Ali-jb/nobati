import { TextField as AriaTextField, Input, Label, Text } from 'react-aria-components';
import { Icon } from './Icon';

interface Props {
  label: string;
  value: string;
  onChange: (value: string) => void;
  /** The longest allowed length (BASE-8). */
  maxLength: number;
  /** How to fix it. Shown below the field. */
  message?: string | null;
  placeholder?: string;
  about?: string;
}

export function TextField({ label, message, placeholder, about, ...props }: Props) {
  return (
    <AriaTextField {...props} className="field" isInvalid={!!message} data-about={about}>
      <Label>
        <b>{label}</b>
      </Label>
      <Input placeholder={placeholder} />
      {message && (
        <Text slot="errorMessage" className="message">
          <Icon name="reminder" />
          {message}
        </Text>
      )}
    </AriaTextField>
  );
}
