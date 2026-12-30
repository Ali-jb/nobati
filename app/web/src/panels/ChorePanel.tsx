// SCREEN-30: add or edit one chore.
import { type FormEvent, useEffect, useState } from 'react';
import { useCommand } from '../data/command';
import type { Chore, Commands } from '../gen/api';
import { t } from '../text';
import { Button } from '../ui/Button';
import { Choice } from '../ui/Choice';
import { ErrorLine } from '../ui/ErrorLine';
import { Panel } from '../ui/Panel';
import { TextField } from '../ui/TextField';
import { DaysField } from './DaysField';
import { IconField } from './IconField';
import { PlanPanel } from './PlanPanel';

type Rating = NonNullable<Chore['my_rating']>;
type Edit = Omit<Commands['editChore']['in'], 'chore'>;

const TYPES = ['daily', 'turn', 'split', 'own'] as const;

interface Props {
  /** null: a new chore. */
  chore: Chore | null;
  living: boolean;
  onClose: () => void;
  /** Called when the change now waits for everyone. */
  onSuggested?: () => void;
}

export function ChorePanel({ chore, living, onClose, onSuggested }: Props) {
  const [name, setName] = useState(chore?.name ?? '');
  const [icon, setIcon] = useState(chore?.icon ?? 'other');
  const [type, setType] = useState<Chore['type']>(chore?.type ?? 'split');
  const [days, setDays] = useState<Chore['days']>(chore?.days ?? []);
  const [rating, setRating] = useState<Rating | null>(chore?.my_rating ?? null);
  const [tried, setTried] = useState(false);
  const [removing, setRemoving] = useState(false);
  const [isSaved, setSaved] = useState(false);
  const add = useCommand('addChore');
  const edit = useCommand('editChore');
  const remove = useCommand('removeChore');
  const forEveryone = useCommand('doForEveryone');
  const [didForEveryone, setDidForEveryone] = useState(false);
  const save = chore ? edit : add;
  // A chore the plan has no room for opens the plan; what is typed stays underneath (PLAN-3).
  const [isPlanOpen, setPlanOpen] = useState(false);
  const needsPlus = add.error === t('error.needs_plus');
  useEffect(() => {
    if (needsPlus) setPlanOpen(true);
  }, [needsPlus]);

  const isRated = type === 'turn' || type === 'split';
  // In a living house a new chore, or another type or number of days, changes the deal (CHORE-9).
  const needsAll =
    living && (!chore || type !== chore.type || (isRated && days.length !== chore.days.length));

  const done = (suggested: boolean) => {
    if (suggested) onSuggested?.();
    onClose();
  };

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setTried(true);
    if (!name.trim()) return;
    const changed: Edit = {};
    if (name !== chore?.name) changed.name = name;
    if (icon !== chore?.icon) changed.icon = icon;
    if (type !== chore?.type) changed.type = type;
    // Without days the server picks one (CHORE-1).
    if (isRated && days.length > 0 && String(days) !== String(chore?.days)) changed.days = days;
    if (isRated && rating && rating !== chore?.my_rating) changed.rating = rating;
    if (chore && Object.keys(changed).length === 0) return done(false);
    const sent = chore
      ? await edit.send({ chore: chore.id, ...changed })
      : await add.send({ ...changed, name });
    if (!sent) return;
    // Stay for the time a panel takes to move, so that a second tap does not land on what is behind it.
    setSaved(true);
    await new Promise((resolve) => setTimeout(resolve, 240));
    done(needsAll);
  };

  const takeOut = async () => {
    if (!chore) return;
    if (living && !removing) return setRemoving(true);
    if (await remove.send({ chore: chore.id })) done(living);
  };

  return (
    <Panel
      title={chore ? t('chore.edit_title', { chore: chore.name }) : t('chore.add_title')}
      isOpen
      onClose={onClose}
      about={chore?.id}
    >
      <form className="stack" onSubmit={submit} noValidate>
        <TextField
          label={t('chore.name')}
          value={name}
          onChange={setName}
          maxLength={24}
          message={tried && !name.trim() ? t('error.form_chore') : null}
        />
        <IconField value={icon} onChange={setIcon} />
        <Choice
          label={t('chore.who')}
          options={TYPES.map((value) => ({
            value,
            label: t(`chore.${value}`),
            hint: t(`chore.${value}_hint`),
          }))}
          value={type}
          onChange={(next) => {
            setType(next);
            // A turn chore has exactly one day.
            if (next === 'turn' && days.length > 1) setDays([]);
          }}
        />
        {isRated && <DaysField type={type} value={days} onChange={setDays} />}
        {isRated && (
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
        {(needsAll || removing) && <p role="status">{t('chore.needs_all')}</p>}
        <ErrorLine error={save.error ?? remove.error ?? forEveryone.error} />
        <Button type="submit" {...save.button} isDisabled={save.button.isDisabled || isSaved}>
          {t(needsAll ? 'chore.suggest' : 'common.save')}
        </Button>
        {living && chore?.type === 'own' && (
          <>
            <Button
              variant="soft"
              {...forEveryone.button}
              onPress={async () => setDidForEveryone(!!(await forEveryone.send({ chore: chore.id })))}
            >
              {t('chore.for_everyone')}
            </Button>
            {didForEveryone && <p role="status">{t('chore.for_everyone_done')}</p>}
          </>
        )}
        {chore && (
          <Button variant="quiet" {...remove.button} onPress={() => void takeOut()}>
            {t('chore.remove')}
          </Button>
        )}
      </form>
      <PlanPanel isOpen={isPlanOpen} onOpenChange={setPlanOpen} />
    </Panel>
  );
}
