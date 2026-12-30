import { type FormEvent, useState } from 'react';
import { useCommand } from '../../data/command';
import type { View } from '../../gen/api';
import { t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';
import { TextField } from '../../ui/TextField';
import { ShareLink } from '../setup/ShareLink';
import type { Part } from './index';

/** The three names. Until a field is touched it follows the view. */
function Names({ view }: { view: View }) {
  const [house, setHouse] = useState<string | null>(null);
  const [cat, setCat] = useState<string | null>(null);
  const [name, setName] = useState<string | null>(null);
  const [tried, setTried] = useState(false);
  const editHouse = useCommand('editHouse');
  const renameMe = useCommand('renameMe');

  const changed = {
    house: house !== null && house !== view.house.name,
    cat: cat !== null && cat !== view.house.cat,
    name: name !== null && name !== view.me.name,
  };

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setTried(true);
    if ((house !== null && !house.trim()) || (name !== null && !name.trim())) return;
    if (changed.house || changed.cat) {
      const sent = await editHouse.send({
        ...(changed.house && { house: house ?? '' }),
        ...(changed.cat && { cat: cat ?? '' }),
      });
      if (!sent) return;
      setHouse(null);
      setCat(null);
    }
    if (changed.name && !(await renameMe.send({ name: name ?? '' }))) return;
    setName(null);
  };

  return (
    <form className="stack" onSubmit={submit} noValidate>
      <TextField
        label={t('settings.house')}
        value={house ?? view.house.name}
        onChange={setHouse}
        maxLength={30}
        message={tried && house !== null && !house.trim() ? t('error.form_house') : null}
      />
      <TextField label={t('settings.cat')} value={cat ?? view.house.cat} onChange={setCat} maxLength={20} />
      <TextField
        label={t('settings.my_name')}
        value={name ?? view.me.name}
        onChange={setName}
        maxLength={20}
        message={tried && name !== null && !name.trim() ? t('error.form_name') : null}
      />
      <ErrorLine error={editHouse.error ?? renameMe.error} />
      <Button
        type="submit"
        isWaiting={editHouse.button.isWaiting || renameMe.button.isWaiting}
        isDisabled={
          editHouse.button.isDisabled ||
          renameMe.button.isDisabled ||
          !(changed.house || changed.cat || changed.name)
        }
      >
        {t('common.save')}
      </Button>
    </form>
  );
}

/** A sample house has no invite link. */
function Invite({ code }: { code: string }) {
  const newInvite = useCommand('newInvite');
  const link = `${window.location.origin}/join/${code}`;
  return (
    <section className="stack invite">
      <h2>{t('settings.invite')}</h2>
      <ShareLink key={link} link={link} />
      <ErrorLine error={newInvite.error} />
      <Button variant="quiet" {...newInvite.button} onPress={() => void newInvite.send({})}>
        {t('settings.new_invite')}
      </Button>
    </section>
  );
}

function OtherDevice() {
  const [code, setCode] = useState<string | null>(null);
  const move = useCommand('createMoveCode');
  return (
    <>
      <Button
        variant="soft"
        {...move.button}
        onPress={async () => setCode((await move.send({}))?.code ?? null)}
      >
        {t('settings.move')}
      </Button>
      <ErrorLine error={move.error} />
      {code && (
        <div className="center" role="status">
          <p>{t('settings.move_text')}</p>
          <p className="display" dir="ltr">
            {code}
          </p>
        </div>
      )}
    </>
  );
}

export function Main({ view, onOpen }: { view: View; onOpen: (part: Part) => void }) {
  const { balance, house, plan } = view;
  return (
    <>
      <Names view={view} />
      {house.invite_code && <Invite code={house.invite_code} />}
      <div className="stack">
        {!view.demo && <OtherDevice />}
        <Button variant="soft" onPress={() => onOpen(plan.everything ? 'cards' : 'plan')}>
          {t('settings.cards')}
        </Button>
        <Button variant="soft" onPress={() => onOpen('plan')}>
          {t('settings.plan')}
        </Button>
        <p>{t(`settings.balance_${balance.house}`)}</p>
        {balance.mine !== null && <p>{t('settings.balance_mine', { n: balance.mine })}</p>}
        {house.members.filter((member) => member.status === 'active').length > 2 && (
          <Button variant="quiet" onPress={() => onOpen('remove')}>
            {t('settings.remove_member')}
          </Button>
        )}
        <Button variant="quiet" onPress={() => onOpen('leave')}>
          {t('settings.leave')}
        </Button>
      </div>
    </>
  );
}
