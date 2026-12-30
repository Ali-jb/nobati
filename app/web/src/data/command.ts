import { useMutation } from '@tanstack/react-query';
import { useEffect, useState } from 'react';
import type { CommandName, Commands } from '../gen/api';
import { t } from '../text';
import { type CommandResult, Failure, postCommand } from './api';
import { putView, refreshView, useOffline } from './view';

/** True once `active` has lasted for the delay. */
function useAfter(active: boolean, delay: number): boolean {
  const [passed, setPassed] = useState(false);
  useEffect(() => {
    if (!active) return;
    const timer = setTimeout(() => setPassed(true), delay);
    return () => {
      clearTimeout(timer);
      setPassed(false);
    };
  }, [active, delay]);
  return active && passed;
}

/**
 * One command. Spread `button` onto the Button that sends it, and show `error` near that button (SCREEN-3).
 * `send` resolves to undefined when the command failed.
 */
export function useCommand<N extends CommandName>(name: N) {
  const offline = useOffline();
  const mutation = useMutation<CommandResult<N>, Error, Commands[N]['in']>({
    mutationFn: (input) => postCommand(name, input),
    onSuccess: (result) => putView(result.view),
    onError: () => refreshView(),
    networkMode: 'always',
  });
  const isWaiting = useAfter(mutation.isPending, 1000);
  const { error } = mutation;

  return {
    send: (input: Commands[N]['in']) => mutation.mutateAsync(input).catch(() => undefined),
    error: error ? t(`error.${error instanceof Failure ? error.code : 'connection'}`) : null,
    reset: mutation.reset,
    button: { isDisabled: mutation.isPending || offline, isWaiting },
  };
}
