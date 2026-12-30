import { QueryClient, useQuery } from '@tanstack/react-query';
import { useSyncExternalStore } from 'react';
import type { View } from '../gen/api';
import { fetchView } from './api';

const KEY = ['view'] as const;
const STORE = 'nobati.view';

export const queryClient = new QueryClient();

/** The last view is kept in the browser, so it shows at once and without a connection (QUAL-3, QUAL-4). */
function stored(): View | undefined {
  try {
    const text = localStorage.getItem(STORE);
    return text ? (JSON.parse(text) as View) : undefined;
  } catch {
    return undefined;
  }
}

function keep(view: View | null) {
  try {
    if (view) localStorage.setItem(STORE, JSON.stringify(view));
    else localStorage.removeItem(STORE);
  } catch {
    // Storage may be full or blocked; the app works without it.
  }
}

/** Replaces the view after a command. A poll still on its way must not overwrite it. */
export async function putView(view: View | null) {
  await queryClient.cancelQueries({ queryKey: KEY });
  keep(view);
  queryClient.setQueryData(KEY, view);
}

export function refreshView() {
  return queryClient.invalidateQueries({ queryKey: KEY });
}

function subscribeOnline(changed: () => void) {
  window.addEventListener('online', changed);
  window.addEventListener('offline', changed);
  return () => {
    window.removeEventListener('online', changed);
    window.removeEventListener('offline', changed);
  };
}

function useViewQuery() {
  return useQuery({
    queryKey: KEY,
    queryFn: async () => {
      const view = await fetchView();
      keep(view);
      return view;
    },
    initialData: stored,
    initialDataUpdatedAt: 0,
    refetchInterval: 5000,
    refetchOnWindowFocus: 'always', // also when the page becomes visible
    refetchOnReconnect: 'always',
    networkMode: 'always',
    retry: false,
  });
}

/** True without a connection, or when the server does not answer. */
export function useOffline(): boolean {
  const online = useSyncExternalStore(subscribeOnline, () => navigator.onLine);
  const { isError } = useViewQuery();
  return !online || isError;
}

/** `view` is undefined while the first answer is on its way, and null without a house. */
export function useView() {
  const { data } = useViewQuery();
  return { view: data, isOffline: useOffline() };
}
