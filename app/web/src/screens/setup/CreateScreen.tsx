// SCREEN-7
import { useState } from 'react';
import { Button as AriaButton } from 'react-aria-components';
import { useCommand } from '../../data/command';
import { catSuggestions, t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';
import { TextField } from '../../ui/TextField';
import { Frame } from './Frame';

export function CreateScreen({ onBack, onCreated }: { onBack: () => void; onCreated?: () => void }) {
  const [house, setHouse] = useState('');
  const [name, setName] = useState('');
  // Emptied, it becomes the default cat name on the server again (HOUSE-1).
  const [cat, setCat] = useState(() => t('ready.cat'));
  const [tried, setTried] = useState(false);
  const create = useCommand('createHouse');

  const submit = async () => {
    setTried(true);
    if (!house.trim() || !name.trim()) return;
    if (await create.send({ house, name, cat })) onCreated?.();
  };

  return (
    <Frame
      step={1}
      onBack={onBack}
      onSubmit={() => void submit()}
      foot={
        <>
          <ErrorLine error={create.error} />
          <Button type="submit" {...create.button}>
            {t('create.submit')}
          </Button>
        </>
      }
    >
      <h1>{t('create.title')}</h1>
      <div className="stack">
        <TextField
          label={t('create.house')}
          placeholder={t('create.house_hint')}
          value={house}
          onChange={setHouse}
          maxLength={30}
          message={tried && !house.trim() ? t('error.form_house') : null}
        />
        <TextField
          label={t('create.name')}
          value={name}
          onChange={setName}
          maxLength={20}
          message={tried && !name.trim() ? t('error.form_name') : null}
        />
        <div>
          <TextField label={t('create.cat')} value={cat} onChange={setCat} maxLength={20} />
          <div className="wrap">
            {catSuggestions.map((suggestion) => (
              <AriaButton key={suggestion} className="sug" onPress={() => setCat(suggestion)}>
                {suggestion}
              </AriaButton>
            ))}
          </div>
        </div>
      </div>
    </Frame>
  );
}
