// SCREEN-31: one suggested change, and my answer to it.
import { useState } from 'react';
import { useCommand } from '../data/command';
import type { Chore, View } from '../gen/api';
import { type Change, personName, subject } from '../screens/home/chores/changes';
import { summary } from '../screens/home/chores/summary';
import { date, joinNames, peopleText, t } from '../text';
import { Button } from '../ui/Button';
import { Choice } from '../ui/Choice';
import { ErrorLine } from '../ui/ErrorLine';
import { Panel } from '../ui/Panel';

type Rating = NonNullable<Chore['my_rating']>;

interface Props {
  view: View;
  change: Change;
  onClose: () => void;
}

function sentence(view: View, change: Change): string | null {
  if (!change.by) return null;
  const name = personName(view, change.by);
  if (change.kind !== 'remove_member')
    return t(`change.${change.kind}`, { name, chore: subject(view, change) });
  if (change.member === view.me.id) return t('change.remove_me', { name });
  return t('change.remove_member', { name, member: subject(view, change) });
}

/** A yes to a chore that becomes one the app splits can carry a rating (CHORE-16). */
function asksRating(view: View, change: Change): boolean {
  const type = change.chore?.type;
  if (!change.needs_me || (type !== 'turn' && type !== 'split')) return false;
  const now = view.chores.find((chore) => chore.id === change.chore_id);
  return change.kind === 'add' || now?.type === 'own' || now?.type === 'daily';
}

export function ChangePanel({ view, change, onClose }: Props) {
  const [rating, setRating] = useState<Rating | null>(null);
  const answer = useCommand('answerChange');
  const withdraw = useCommand('withdrawChange');
  const { chore } = change;
  const who = sentence(view, change);
  const agreed = peopleText('change.yes_so_far', change.accepted, view.house.members, view.me.id);
  const days = chore?.days.map((day) => t(`days.${day}`)) ?? [];

  const reply = async (accept: boolean) => {
    const rated = accept && rating ? { rating } : {};
    if (await answer.send({ change: change.id, accept, ...rated })) onClose();
  };

  return (
    <Panel title={subject(view, change)} isOpen onClose={onClose} about={change.id}>
      <div className="stack">
        {who && <p>{who}</p>}
        {chore && change.kind !== 'remove' && (
          <p>
            <b>{chore.name}</b>
            <small>{summary(chore)}</small>
            {days.length > 0 && chore.type !== 'daily' && <small>{joinNames(days)}</small>}
          </p>
        )}
        {change.starts && (
          <p>
            {t(change.state === 'accepted' ? 'chores.starts' : 'change.starts', {
              date: date(change.starts),
            })}
          </p>
        )}
        {agreed && <p>{agreed}</p>}
        {asksRating(view, change) && (
          <Choice
            variant="rate"
            label={t('chore.my_rating')}
            options={([1, 2, 3, 4, 5] as const).map((n) => ({
              value: `${n}`,
              label: t('rate.value', { n }),
            }))}
            value={rating ? `${rating}` : null}
            onChange={(v) => setRating(Number(v) as Rating)}
            ends={[t('rate.easy'), t('rate.hate')]}
          />
        )}
        <ErrorLine error={answer.error ?? withdraw.error} />
        {change.needs_me && (
          <>
            <Button {...answer.button} onPress={() => void reply(true)}>
              {t('change.yes')}
            </Button>
            <Button variant="soft" {...answer.button} onPress={() => void reply(false)}>
              {t('change.no')}
            </Button>
          </>
        )}
        {change.by === view.me.id && change.state === 'open' && (
          <Button
            variant="soft"
            {...withdraw.button}
            onPress={async () => (await withdraw.send({ change: change.id })) && onClose()}
          >
            {t('change.withdraw')}
          </Button>
        )}
      </div>
    </Panel>
  );
}
