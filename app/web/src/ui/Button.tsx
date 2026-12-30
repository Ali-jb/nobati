import type { ReactNode } from 'react';
import { Button as AriaButton, type ButtonProps as AriaProps } from 'react-aria-components';
import { t } from '../text';

export interface ButtonProps extends Omit<AriaProps, 'children' | 'className' | 'isPending'> {
  /** brick is the one main button of a screen or panel. */
  variant?: 'brick' | 'soft' | 'quiet' | 'warm';
  isWaiting?: boolean;
  /** For a soft button on the mist background. */
  onMist?: boolean;
  /** For a button inside a row. */
  isSmall?: boolean;
  about?: string;
  children: ReactNode;
}

export function Button(all: ButtonProps) {
  const { variant = 'brick', isWaiting, onMist, isSmall, about, children, ...props } = all;
  const look = variant === 'brick' ? '' : variant;
  const classes = ['btn', look, onMist ? 'on-mist' : '', isSmall ? 'small' : ''];
  return (
    <AriaButton {...props} className={classes.filter(Boolean).join(' ')} data-about={about}>
      {isWaiting ? t('common.wait') : children}
    </AriaButton>
  );
}
