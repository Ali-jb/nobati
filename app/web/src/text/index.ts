// Every text of the app comes from here (SCREEN-5).
import { copy } from '../gen/copy';

type Copy = typeof copy;
type Paths<T> = {
  [K in keyof T & string]: T[K] extends string
    ? K
    : T[K] extends readonly unknown[]
      ? never
      : `${K}.${Paths<T[K]>}`;
}[keyof T & string];

export type CopyKey = Paths<Copy>;
export type Values = Record<string, string | number>;

const numberFormat = new Intl.NumberFormat('fa-IR');
const persianDate = new Intl.DateTimeFormat('en-US-u-ca-persian-nu-latn', {
  month: 'numeric',
  day: 'numeric',
  timeZone: 'UTC',
});
const DAYS = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'] as const;
/** Arabic letter mark: keeps the percent sign left of a number that stands alone. */
const MARK = '\u061c';

export function number(value: number): string {
  return numberFormat.format(value);
}

/** Persian digits inside a text, such as a time "19:05". */
export function digits(text: string): string {
  return text.replace(/\d/g, (d) => String.fromCharCode(0x06f0 + Number(d)));
}

export function t(key: CopyKey, values: Values = {}): string {
  let found: unknown = copy;
  for (const part of key.split('.')) found = (found as Record<string, unknown>)[part];
  return String(found).replace(/\{(\w+)\}/g, (whole, name: string) => {
    const value = values[name];
    if (value === undefined) return whole;
    return typeof value === 'number' ? number(value) : value;
  });
}

export const catSuggestions: readonly string[] = copy.create.cat_suggestions;

export function percent(n: number): string {
  return MARK + t('common.percent', { n });
}

/** The weekday name of a date, or of a date and time. */
export function weekday(iso: string): string {
  return t(`days.${DAYS[new Date(`${iso.slice(0, 10)}T12:00:00Z`).getUTCDay()] ?? 'sat'}`);
}

/** A date such as 2026-12-28 as weekday, day and Jalali month. */
export function date(iso: string): string {
  const moment = new Date(`${iso.slice(0, 10)}T12:00:00Z`);
  const parts = persianDate.formatToParts(moment);
  const part = (type: string) => Number(parts.find((p) => p.type === type)?.value);
  return t('common.date', {
    weekday: t(`days.${DAYS[moment.getUTCDay()] ?? 'sat'}`),
    day: part('day'),
    month: copy.months[part('month') - 1] ?? '',
  });
}

/** The time of day of a date and time such as 2026-12-28T19:00. */
export function time(iso: string): string {
  return digits(iso.slice(11, 16));
}

export function joinNames(names: readonly string[]): string {
  if (names.length < 2) return names[0] ?? '';
  const head = names.slice(0, -1).join(t('common.comma'));
  return `${head}${t('common.and')}${names.at(-1)}`;
}

type ListKey = { [K in CopyKey]: `${K}_one` extends CopyKey ? K : never }[CopyKey];

/** A list such as who accepted: leaves me out, uses `_one` for one person, null for nobody. */
export function peopleText(
  key: ListKey,
  ids: readonly string[],
  members: readonly { id: string; name: string }[],
  me: string,
): string | null {
  const names = members.filter((m) => m.id !== me && ids.includes(m.id)).map((m) => m.name);
  const [first] = names;
  if (first === undefined) return null;
  if (names.length === 1) return t(`${key}_one` as CopyKey, { name: first });
  return t(key, { names: joinNames(names) });
}
