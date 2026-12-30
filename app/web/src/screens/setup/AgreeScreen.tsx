// SCREEN-15, SCREEN-16 and SCREEN-34
import { useState } from 'react';
import { useCommand } from '../../data/command';
import type { View } from '../../gen/api';
import { peopleText, t } from '../../text';
import { Button } from '../../ui/Button';
import { ErrorLine } from '../../ui/ErrorLine';
import { ChoreIcon, Icon } from '../../ui/Icon';
import { Frame } from './Frame';
import { Avatar } from './parts';
import { SwapPanel } from './SwapPanel';
import { WhyPanel } from './WhyPanel';

function title(view: View): string {
  if (view.me.status === 'arriving') return t('agree.move_in_me');
  const arriving = view.house.members.find((member) => member.status === 'arriving');
  return arriving ? t('agree.move_in', { name: arriving.name }) : t('agree.title');
}

/** Each person with their chores, in joining order. */
function People({ view }: { view: View }) {
  return (
    <div className="card gap">
      {view.house.members.map((member) => (
        <div key={member.id} className="person" data-about={member.id}>
          <Avatar member={member} />
          <div>
            <b>{member.name}</b>
            <div className="wrap">
              {view.chores
                .filter((chore) => view.draft?.owners[chore.id] === member.id)
                .map((chore) => (
                  <span key={chore.id} className="chip">
                    <ChoreIcon icon={chore.icon} />
                    {chore.name}
                  </span>
                ))}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

/** The chores nobody is given: no names. */
function NotSplit({ view }: { view: View }) {
  const chores = view.chores.filter((chore) => chore.type === 'daily' || chore.type === 'own');
  if (chores.length === 0) return null;
  return (
    <section aria-labelledby="not-split">
      <h2 id="not-split">{t('agree.not_split')}</h2>
      {chores.map((chore) => (
        <div key={chore.id} className="line">
          <b>{chore.name}</b>
          <span>{t(`chore.${chore.type}`)}</span>
        </div>
      ))}
    </section>
  );
}

function Accepted({ view }: { view: View }) {
  const ids = view.draft?.accepted ?? [];
  const text = peopleText('agree.accepted', ids, view.house.members, view.me.id);
  if (!text) return null;
  return (
    <div className="accepted">
      {view.house.members
        .filter((member) => member.id !== view.me.id && ids.includes(member.id))
        .map((member) => (
          <Avatar key={member.id} member={member} mini />
        ))}
      <span>{text}</span>
    </div>
  );
}

export function AgreeScreen({ view, onBack }: { view: View; onBack?: () => void }) {
  const [panel, setPanel] = useState<'swap' | 'why' | null>(null);
  const accept = useCommand('acceptSplit');
  const mine = view.draft?.accepted.includes(view.me.id);
  const swap = (
    <Button variant="soft" onMist onPress={() => setPanel('swap')}>
      <Icon name="swap" />
      {t('agree.swap')}
    </Button>
  );
  return (
    <Frame
      step={5}
      onBack={onBack}
      foot={
        <>
          <Accepted view={view} />
          <ErrorLine error={accept.error} />
          {mine ? (
            <>
              <p className="center">{t('agree.accepted_by_me')}</p>
              {swap}
            </>
          ) : (
            <div className="two">
              <Button {...accept.button} onPress={() => void accept.send({})}>
                {t('agree.accept')}
              </Button>
              {swap}
            </div>
          )}
        </>
      }
    >
      <h1>{title(view)}</h1>
      <p>{t('agree.text')}</p>
      {view.draft?.changed && (
        <p className="chip open gap" role="status">
          {t('agree.changed')}
        </p>
      )}
      <People view={view} />
      <NotSplit view={view} />
      <Button variant="quiet" onPress={() => setPanel('why')}>
        {t('agree.why')}
      </Button>
      {panel === 'swap' && <SwapPanel view={view} onClose={() => setPanel(null)} />}
      {panel === 'why' && <WhyPanel onClose={() => setPanel(null)} />}
    </Frame>
  );
}
