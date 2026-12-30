import { Button } from 'react-aria-components';
import { useLocation, useNavigate } from 'react-router';
import { t } from '../text';
import { Icon } from './Icon';

const TABS = [
  { path: '/', key: 'tabs.week', icon: 'week' },
  { path: '/house', key: 'tabs.house', icon: 'house' },
  { path: '/chores', key: 'tabs.chores', icon: 'chores' },
] as const;

/** needsMe puts a dot on the chores tab (SCREEN-29). */
export function TabBar({ needsMe = false }: { needsMe?: boolean }) {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  return (
    <nav className="tabs">
      {TABS.map((tab) => (
        <Button
          key={tab.path}
          className={pathname === tab.path ? 'on' : ''}
          aria-current={pathname === tab.path ? 'page' : undefined}
          onPress={() => navigate(tab.path)}
        >
          <Icon name={tab.icon} />
          <span>{t(tab.key)}</span>
          {needsMe && tab.path === '/chores' && (
            <i className="dot">
              <span className="sr">{t('tabs.needs_you')}</span>
            </i>
          )}
        </Button>
      ))}
    </nav>
  );
}
