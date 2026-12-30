// Interface and chore icons, drawn inline so they take the text colour.
const files = import.meta.glob<string>('@design/assets/{icons,chores}/*.svg', {
  query: '?raw',
  import: 'default',
  eager: true,
});

// The files are drawn in ink; inside the app they follow the text around them.
const icons = new Map(
  Object.entries(files).map(([path, svg]) => [
    path.split('/').slice(-2).join('/').replace('.svg', ''),
    svg.replace(/(stroke|fill)="#[0-9a-fA-F]{6}"/g, '$1="currentColor"'),
  ]),
);

export type IconName =
  | 'add'
  | 'chores'
  | 'close'
  | 'done'
  | 'edit'
  | 'forward'
  | 'house'
  | 'invite'
  | 'private'
  | 'reminder'
  | 'remove'
  | 'settings'
  | 'swap'
  | 'thanks'
  | 'undo'
  | 'week';

function Svg({ path }: { path: string }) {
  return (
    <span
      className="icon"
      aria-hidden="true"
      // biome-ignore lint/security/noDangerouslySetInnerHtml: our own files, read at build time
      dangerouslySetInnerHTML={{ __html: icons.get(path) ?? '' }}
    />
  );
}

export function Icon({ name }: { name: IconName }) {
  return <Svg path={`icons/${name}`} />;
}

export function ChoreIcon({ icon }: { icon: string }) {
  return <Svg path={icons.has(`chores/${icon}`) ? `chores/${icon}` : 'chores/other'} />;
}
