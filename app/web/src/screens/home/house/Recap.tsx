// SCREEN-27: what the house did together last week.
import { useCommand } from '../../../data/command';
import type { View } from '../../../gen/api';
import { t } from '../../../text';
import { Button } from '../../../ui/Button';
import { ErrorLine } from '../../../ui/ErrorLine';
import { Icon } from '../../../ui/Icon';
import { Avatar } from '../../setup/parts';

type Line = NonNullable<View['recap']>['lines'][number];

function LineRow({ view, line }: { view: View; line: Line }) {
  const thank = useCommand('sendThanks');
  const member = view.house.members.find((one) => one.id === line.member);
  if (!member) return null;
  return (
    <li className="row" data-about={member.id}>
      <Avatar member={member} />
      <div>
        <b>{member.name}</b>
        <small>{t(`recap.${line.key}`, line.values)}</small>
        <ErrorLine error={thank.error} />
      </div>
      {member.id !== view.me.id && (
        <Button
          variant="warm"
          isSmall
          {...thank.button}
          isDisabled={thank.button.isDisabled || !line.can_thank}
          onPress={() => void thank.send({ recap_member: member.id })}
        >
          <Icon name="thanks" />
          {t('recap.thank')}
        </Button>
      )}
    </li>
  );
}

function summary(recap: NonNullable<View['recap']>): string {
  if (recap.lines.length === 0 && recap.done === 0) return t('recap.done_zero');
  return t('recap.done', { n: recap.done });
}

export function Recap({ view }: { view: View }) {
  const { recap } = view;
  return (
    <section aria-labelledby="recap">
      <h2 id="recap">{t('recap.title')}</h2>
      <p>{recap ? summary(recap) : t('recap.none')}</p>
      {recap && recap.lines.length > 0 && (
        <ul className="list gap">
          {recap.lines.map((line) => (
            <LineRow key={line.member} view={view} line={line} />
          ))}
        </ul>
      )}
    </section>
  );
}
