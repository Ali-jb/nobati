// The commands about a turn, with one place for what went wrong (SCREEN-3).
import { useCommand } from '../../../data/command';

export function useTurnCommands() {
  const commands = {
    markDone: useCommand('markDone'),
    undoDone: useCommand('undoDone'),
    cantToday: useCommand('cantToday'),
    takeTurn: useCommand('takeTurn'),
    drawCard: useCommand('drawCard'),
    finishCard: useCommand('finishCard'),
    sendThanks: useCommand('sendThanks'),
  };
  const all = Object.values(commands);
  return {
    /** True when the server did it. */
    async run(name: keyof typeof commands, turn: string): Promise<boolean> {
      for (const command of all) command.reset();
      return (await commands[name].send({ turn })) !== undefined;
    },
    button: (name: keyof typeof commands) => commands[name].button,
    error: all.find((command) => command.error)?.error ?? null,
  };
}

export type TurnCommands = ReturnType<typeof useTurnCommands>;

export function ErrorLine({ error }: { error: string | null }) {
  return error ? (
    <p className="message-error" role="alert">
      {error}
    </p>
  ) : null;
}
