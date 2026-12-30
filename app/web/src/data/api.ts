// The only place that talks to the server. See specs/api.yaml.
import type { CommandName, Commands, ErrorCode, View } from '../gen/api';

/** `connection` is the screen's own code for a request that got no usable answer. */
export type FailureCode = ErrorCode | 'connection';

export class Failure extends Error {
  readonly code: FailureCode;

  constructor(code: FailureCode) {
    super(code);
    this.code = code;
  }
}

export type CommandResult<N extends CommandName> = { view: View | null } & Commands[N]['gives'];

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  let body: unknown;
  try {
    response = await fetch(path, { ...init, signal: AbortSignal.timeout(10_000) });
    body = await response.json();
  } catch {
    throw new Failure('connection');
  }
  if (!response.ok) {
    throw new Failure((body as { error?: ErrorCode }).error ?? 'connection');
  }
  return body as T;
}

/** null means this browser has no house. */
export async function fetchView(): Promise<View | null> {
  try {
    return (await request<{ view: View }>('/api/view')).view;
  } catch (error) {
    if (error instanceof Failure && error.code === 'not_member') return null;
    throw error;
  }
}

export function postCommand<N extends CommandName>(
  name: N,
  input: Commands[N]['in'],
): Promise<CommandResult<N>> {
  return request(`/api/${name}`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(input),
  });
}
