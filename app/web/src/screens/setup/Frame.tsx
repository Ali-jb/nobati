// The layout every screen here shares: steps at the top, content, main button at the bottom.
import type { FormEvent, ReactNode } from 'react';
import { useOffline } from '../../data/view';
import { OfflineLine } from '../../ui/OfflineLine';
import { ProgressSteps } from '../../ui/ProgressSteps';

interface Props {
  step?: 1 | 2 | 3 | 4 | 5;
  onBack?: () => void;
  night?: boolean;
  center?: boolean;
  foot?: ReactNode;
  /** With this the screen is a form, so the keyboard's enter key sends it. */
  onSubmit?: () => void;
  children: ReactNode;
}

export function Frame({ step, onBack, night, center, foot, onSubmit, children }: Props) {
  const isOffline = useOffline();
  const className = night ? 'app night' : 'app';
  const content = (
    <>
      {step && <ProgressSteps step={step} onBack={onBack} />}
      <OfflineLine isOffline={isOffline} />
      <main className={center ? 'center' : undefined}>{children}</main>
      {foot && <div className="foot">{foot}</div>}
    </>
  );
  if (!onSubmit) return <div className={className}>{content}</div>;
  const submit = (event: FormEvent) => {
    event.preventDefault();
    onSubmit();
  };
  return (
    <form className={className} onSubmit={submit} noValidate>
      {content}
    </form>
  );
}
