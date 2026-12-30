// SCREEN-8
import { useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Failure, postCommand } from '../../data/api';
import { errorText, useCommand } from '../../data/command';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';
import { TextField } from '../../ui/TextField';
import { Frame } from './Frame';

interface Props {
  code: string;
  onBack: () => void;
  onCreate: () => void;
}

/** The house is full or the link is bad: say so and offer a house of my own. */
function NoEntry({ text, onBack, onCreate }: { text: string; onBack: () => void; onCreate: () => void }) {
  return (
    <Frame step={1} onBack={onBack} center foot={<Button onPress={onCreate}>{t('start.create')}</Button>}>
      <h1>{text}</h1>
    </Frame>
  );
}

export function JoinScreen({ code, onBack, onCreate }: Props) {
  const [name, setName] = useState('');
  const [tried, setTried] = useState(false);
  const join = useCommand('joinHouse');
  const preview = useQuery({
    queryKey: ['invite', code],
    queryFn: () => postCommand('previewInvite', { code }),
    retry: false,
    gcTime: 0,
    refetchOnWindowFocus: false,
  });

  const failed = preview.error instanceof Failure ? preview.error.code : null;
  const invite = preview.data;
  if (failed === 'bad_link') return <NoEntry text={t('join.bad_link')} onBack={onBack} onCreate={onCreate} />;
  if (invite?.full) return <NoEntry text={t('join.full')} onBack={onBack} onCreate={onCreate} />;
  if (!invite) {
    return (
      <Frame step={1} onBack={onBack}>
        <ErrorLine error={preview.error ? errorText(failed ?? 'connection') : null} />
      </Frame>
    );
  }

  const submit = async () => {
    setTried(true);
    if (!name.trim()) return;
    // After a failure the house may have changed, so look again (SCREEN-3).
    if (!(await join.send({ code, name }))) await preview.refetch();
  };

  return (
    <Frame
      step={1}
      onBack={onBack}
      onSubmit={() => void submit()}
      foot={
        <>
          <ErrorLine error={join.error} />
          <Button type="submit" {...join.button}>
            {t('join.submit')}
          </Button>
        </>
      }
    >
      <h1>{t('join.title', { house: invite.house })}</h1>
      <p>{t('join.people', { n: invite.people })}</p>
      <div className="stack">
        <TextField
          label={t('join.name')}
          value={name}
          onChange={setName}
          maxLength={20}
          message={tried && !name.trim() ? t('error.form_name') : null}
        />
      </div>
    </Frame>
  );
}
