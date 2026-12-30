// What the three tabs share: the offline line, the page and the tab bar.
import type { ReactNode } from 'react';
import { useView } from '../../data/view';
import { OfflineLine } from '../../ui/OfflineLine';
import { TabBar } from '../../ui/TabBar';

interface Props {
  /** Stands above the page and spans its whole width. */
  top?: ReactNode;
  children?: ReactNode;
  /** The main button of the tab, kept above the tab bar. */
  foot?: ReactNode;
}

export function Frame({ top, children, foot }: Props) {
  const { view, isOffline } = useView();
  // A change, or a move-in draft, that waits for my answer (SCREEN-29, SCREEN-34).
  const needsMe =
    !!view &&
    (view.changes.some((change) => change.needs_me) ||
      (!!view.draft && !view.draft.accepted.includes(view.me.id)));
  return (
    <div className="app">
      <OfflineLine isOffline={isOffline} />
      {top && <div className="roomtop">{top}</div>}
      <main>{children}</main>
      {foot && <div className="foot above-tabs">{foot}</div>}
      <TabBar needsMe={needsMe} />
    </div>
  );
}
