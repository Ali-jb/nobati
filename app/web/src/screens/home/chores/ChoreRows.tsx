// SCREEN-29 and SCREEN-34: changes that need me first, then other changes, then the chores.
import type { ReactNode } from 'react';
import { Button } from 'react-aria-components';
import type { View } from '../../../gen/api';
import { date, t } from '../../../text';
import { ChoreIcon, Icon } from '../../../ui/Icon';
import { Pill } from '../../../ui/Pill';
import { Avatar } from '../../setup/parts';
import { type Change, personName, subject } from './changes';
import { summary } from './summary';

interface RowProps {
  about?: string;
  picture: ReactNode;
  title: string;
  text?: string | null;
  pill?: ReactNode;
  onPress: () => void;
}

function Row({ about, picture, title, text, pill, onPress }: RowProps) {
  return (
    <li className="row" data-about={about}>
      <Button className="row-button" onPress={onPress}>
        {picture}
        <span className="row-text">
          <b>{title}</b>
          {text && <small>{text}</small>}
          {pill}
        </span>
        <span className="go">
          <Icon name="forward" />
        </span>
      </Button>
    </li>
  );
}

const picture = (icon: string) => (
  <i className="ico">
    <ChoreIcon icon={icon} />
  </i>
);

function changePicture(view: View, change: Change): ReactNode {
  const member = view.house.members.find((one) => one.id === change.member);
  if (member) return <Avatar member={member} />;
  const chore = change.chore ?? view.chores.find((one) => one.id === change.chore_id);
  return picture(chore?.icon ?? 'other');
}

function changePill(change: Change): ReactNode {
  if (change.needs_me) return <Pill variant="open">{t('chores.your_opinion')}</Pill>;
  if (change.state === 'accepted' && change.starts)
    return <Pill>{t('chores.starts', { date: date(change.starts) })}</Pill>;
  return <Pill>{t('chores.waiting')}</Pill>;
}

interface Props {
  view: View;
  onChore: (chore: string) => void;
  onChange: (change: string) => void;
  onMoveIn: () => void;
}

/** A move-in draft appears like a change (SCREEN-34). */
function MoveIn({ view, onPress }: { view: View; onPress: () => void }) {
  const { draft, house, me } = view;
  if (!draft) return null;
  const arriving = house.members.find((member) => member.status === 'arriving');
  let pill = <Pill variant="open">{t('chores.your_opinion')}</Pill>;
  if (draft.accepted.includes(me.id)) {
    const all = house.members.every((member) => draft.accepted.includes(member.id));
    pill = <Pill>{all ? t('chores.starts', { date: date(draft.starts) }) : t('chores.waiting')}</Pill>;
  }
  return (
    <Row
      picture={arriving ? <Avatar member={arriving} /> : picture('other')}
      title={arriving ? t('agree.move_in', { name: arriving.name }) : t('agree.title')}
      pill={pill}
      onPress={onPress}
    />
  );
}

export function ChoreRows({ view, onChore, onChange, onMoveIn }: Props) {
  const changeRow = (change: Change) => (
    <Row
      key={change.id}
      about={change.id}
      picture={changePicture(view, change)}
      title={subject(view, change)}
      text={change.by && t('chores.suggested_by', { name: personName(view, change.by) })}
      pill={changePill(change)}
      onPress={() => onChange(change.id)}
    />
  );
  const draftNeedsMe = !!view.draft && !view.draft.accepted.includes(view.me.id);
  const moveIn = <MoveIn view={view} onPress={onMoveIn} />;

  return (
    <ul className="list">
      {draftNeedsMe && moveIn}
      {view.changes.filter((change) => change.needs_me).map(changeRow)}
      {!draftNeedsMe && moveIn}
      {view.changes.filter((change) => !change.needs_me).map(changeRow)}
      {view.chores.map((chore) => (
        <Row
          key={chore.id}
          about={chore.id}
          picture={picture(chore.icon)}
          title={chore.name}
          text={summary(chore)}
          onPress={() => onChore(chore.id)}
        />
      ))}
    </ul>
  );
}
