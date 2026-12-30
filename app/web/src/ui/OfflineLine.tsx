import { t } from '../text';

/** The calm line at the top while there is no connection (QUAL-4). Give it `isOffline` from useView. */
export function OfflineLine({ isOffline }: { isOffline: boolean }) {
  return isOffline ? (
    <p className="center" role="status">
      {t('common.offline')}
    </p>
  ) : null;
}
