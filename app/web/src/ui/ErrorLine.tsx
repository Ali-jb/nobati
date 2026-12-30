import { Icon } from './Icon';

/** Why a command failed, shown near its button (SCREEN-3). */
export function ErrorLine({ error }: { error: string | null }) {
  return error ? (
    <p className="error" role="alert">
      <Icon name="reminder" />
      {error}
    </p>
  ) : null;
}
