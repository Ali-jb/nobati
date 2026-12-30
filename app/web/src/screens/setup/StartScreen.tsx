// SCREEN-6
import wordmark from '@design/assets/logos/wordmark.svg';
import { useState } from 'react';
import { useCommand } from '../../data/command';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';
import { TextField } from '../../ui/TextField';
import { Frame } from './Frame';

function MoveCode() {
  const [isOpen, setOpen] = useState(false);
  const [code, setCode] = useState('');
  const move = useCommand('useMoveCode');

  if (!isOpen) {
    return (
      <Button variant="quiet" onPress={() => setOpen(true)}>
        {t('start.move_enter')}
      </Button>
    );
  }
  return (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        if (code.trim()) void move.send({ code: code.trim() });
      }}
    >
      <TextField label={t('start.move_enter')} value={code} onChange={setCode} maxLength={8} />
      <Button type="submit" variant="soft" onMist {...move.button}>
        {t('start.move_submit')}
      </Button>
      <ErrorLine error={move.error} />
    </form>
  );
}

export function StartScreen({ onCreate }: { onCreate: () => void }) {
  const demo = useCommand('createDemo');
  return (
    <Frame
      center
      foot={
        <>
          <Button onPress={onCreate}>{t('start.create')}</Button>
          <Button variant="soft" onMist {...demo.button} onPress={() => void demo.send({ start: 'story' })}>
            {t('start.demo')}
          </Button>
          <ErrorLine error={demo.error} />
        </>
      }
    >
      <img className="brand" src={wordmark} alt={t('common.app')} />
      <h1>{t('common.tagline')}</h1>
      <p className="gap">{t('start.join_hint')}</p>
      <div className="gap">
        <MoveCode />
      </div>
    </Frame>
  );
}
