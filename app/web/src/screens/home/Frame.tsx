// What the three tabs share: the offline line, the page and the tab bar.
import type { ReactNode } from 'react';
import { useView } from '../../data/view';
import { OfflineLine } from '../../ui/OfflineLine';
import { TabBar } from '../../ui/TabBar';

interface Props {
  /** Stands above the page and spans its whole width. */
  top?: ReactNode;
  children?: ReactNode;
}

export function Frame({ top, children }: Props) {
  const { view, isOffline } = useView();
  return (
    <div className="app">
      <OfflineLine isOffline={isOffline} />
      {top && <div className="roomtop">{top}</div>}
      <main>{children}</main>
      <TabBar needsMe={view?.changes.some((change) => change.needs_me) ?? false} />
    </div>
  );
}
