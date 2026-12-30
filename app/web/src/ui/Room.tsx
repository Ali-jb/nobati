// The shared room: the empty room, the items that have arrived and the cat (GAME-3).
import cat from '@design/assets/illustrations/cat-sit.svg';
import frame from '@design/assets/illustrations/item-frame.svg';
import lamp from '@design/assets/illustrations/item-lamp.svg';
import plant from '@design/assets/illustrations/item-plant.svg';
import rug from '@design/assets/illustrations/item-rug.svg';
import samovar from '@design/assets/illustrations/item-samovar.svg';
import shelf from '@design/assets/illustrations/item-shelf.svg';
import tea from '@design/assets/illustrations/item-tea.svg';
import base from '@design/assets/illustrations/room-empty.svg';
import { joinNames, t } from '../text';

// In drawing order: the rug lies under everything, the tea glass stands on the shelf.
const ITEMS = { rug, shelf, tea, frame, lamp, plant, samovar };
const ORDER = Object.keys(ITEMS) as (keyof typeof ITEMS)[];

/** The dashed outline takes the place of the item it stands for. */
const OUTLINE = {
  left: 'calc(var(--x)/390*100%)',
  top: 'calc(var(--y)/384*100%)',
  width: 'calc(var(--w)/390*100%)',
  height: 'calc(var(--h)/384*100%)',
};

interface Props {
  items: readonly string[];
  /** The item to outline, if any. */
  next?: string | null;
}

export function Room({ items, next }: Props) {
  const there = ORDER.filter((item) => items.includes(item));
  const label = there.length
    ? t('room.description', { items: joinNames(there.map((item) => t(`room.${item}`))) })
    : t('room.description_empty');
  return (
    <div className="scene" role="img" aria-label={label}>
      <img className="base" src={base} alt="" />
      {there.map((item) => (
        <img key={item} className={item} src={ITEMS[item]} alt="" data-about={item} />
      ))}
      {next && <span className={`next ${next}`} style={OUTLINE} />}
      <img className="cat" src={cat} alt="" />
    </div>
  );
}
