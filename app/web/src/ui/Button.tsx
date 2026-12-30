import type { ReactNode } from 'react';
import { Button as AriaButton, type ButtonProps as AriaProps } from 'react-aria-components';
import { t } from '../text';

export interface ButtonProps extends Omit<AriaProps, 'children' | 'className' | 'isPending'> {
  /** brick is the one main button of a screen or panel. */
  variant?: 'brick' | 'soft' | 'quiet' | 'warm';
  isWaiting?: boolean;
  /** For a soft button on the mist background. */
  onMist?: boolean;
  about?: string;
  children: ReactNode;
}

export function Button({ variant = 'brick', isWaiting, onMist, about, children, ...props }: ButtonProps) {
  const classes = ['btn', variant === 'brick' ? '' : variant, onMist ? 'on-mist' : ''];
  return (
    <AriaButton {...props} className={classes.filter(Boolean).join(' ')} data-about={about}>
      {isWaiting ? t('common.wait') : children}
    </AriaButton>
  );
}
