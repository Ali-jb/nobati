import happy from '@design/assets/illustrations/cat-happy.svg';
import sit from '@design/assets/illustrations/cat-sit.svg';
import sleep from '@design/assets/illustrations/cat-sleep.svg';
import type { ReactNode } from 'react';

const PICTURES = { sit, happy, sleep };

interface Props {
  mood?: keyof typeof PICTURES;
  /** With a name the cat speaks in a bubble; without one it rests above the line (empty screens). */
  name?: string;
  about?: string;
  children: ReactNode;
}

export function Cat({ mood = 'sit', name, about, children }: Props) {
  return (
    <div className={name ? 'cat' : 'empty'} data-about={about}>
      <img src={PICTURES[mood]} alt="" />
      <div>
        {name && <b>{name}</b>}
        {children}
      </div>
    </div>
  );
}
