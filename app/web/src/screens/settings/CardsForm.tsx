// The house's own make-up cards (WEEK-21). An emptied field takes its card out.
import { type FormEvent, useState } from 'react';
import { useCommand } from '../../data/command';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';
import { TextField } from '../../ui/TextField';

const MOST = 12;

export function CardsForm({ cards, onDone }: { cards: string[]; onDone: () => void }) {
  const [texts, setTexts] = useState(cards);
  const set = useCommand('setCards');
  // One empty field more, to add a card.
  const fields = texts.length < MOST && texts.at(-1) !== '' ? [...texts, ''] : texts;

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    // The server says when there are too few, too many or two the same.
    if (await set.send({ cards: texts.filter((text) => text.trim()) })) onDone();
  };

  return (
    <form className="stack" onSubmit={submit} noValidate>
      {fields.map((text, i) => (
        <TextField
          // biome-ignore lint/suspicious/noArrayIndexKey: the place is what a card is called
          key={i}
          label={t('cards.face_down', { n: i + 1 })}
          value={text}
          onChange={(next) => setTexts(fields.with(i, next).slice(0, Math.max(texts.length, i + 1)))}
          maxLength={40}
        />
      ))}
      <ErrorLine error={set.error} />
      <Button type="submit" {...set.button}>
        {t('common.save')}
      </Button>
    </form>
  );
}
