// Stands in for every screen until it is built.
import wordmark from '@design/assets/logos/wordmark.svg';
import { t } from '../text';

export function Blank() {
  return (
    <div className="app">
      <main>
        <img className="brand" src={wordmark} alt={t('common.app')} />
      </main>
    </div>
  );
}
