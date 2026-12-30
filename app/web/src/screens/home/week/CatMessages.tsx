// What the cat says between the card and the list: the reminder (SCREEN-19) and the news (SCREEN-23).
import { Button } from 'react-aria-components';
import { useCommand } from '../../../data/command';
import type { View } from '../../../gen/api';
import { date, joinNames, t, type Values, weekday } from '../../../text';
import { Cat } from '../../../ui/Cat';
import { Icon } from '../../../ui/Icon';
import { ErrorLine } from './useTurnCommands';

export function Reminder({ view }: { view: View }) {
  const chores = view.turns.filter((turn) => view.reminder.includes(turn.id)).map((turn) => turn.name);
  if (chores.length === 0) return null;
  return (
    <div className="after-card">
      <Cat name={view.house.cat}>
        <p>{t('week.reminder', { chore: joinNames(chores) })}</p>
      </Cat>
    </div>
  );
}

type News = View['news'][number];

/** Items come as keys and days as dates; names are ready to show. */
function words({ values }: News): Values {
  const out: Values = { ...values };
  if (typeof values.item === 'string') out.item = t(`room.${values.item as 'rug'}`);
  if (typeof values.day === 'string') out.day = weekday(values.day);
  if (typeof values.date === 'string') out.date = date(values.date);
  return out;
}

export function NewsMessage({ view }: { view: View }) {
  const seen = useCommand('seenNews');
  const [news] = view.news;
  if (!news) return null;
  return (
    <div className="after-card">
      <Cat name={view.house.cat} mood={news.key === 'item_arrived' ? 'happy' : 'sit'}>
        <Button
          className="close"
          aria-label={t('common.close')}
          isDisabled={seen.button.isDisabled}
          onPress={() => seen.send({ news: news.id })}
        >
          <Icon name="close" />
        </Button>
        <p>{t(`news.${news.key}`, words(news))}</p>
      </Cat>
      <ErrorLine error={seen.error} />
    </div>
  );
}
