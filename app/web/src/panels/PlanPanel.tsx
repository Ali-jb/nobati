// SCREEN-33: what the house has now, and buying Nobati Plus (pretend, PLAN-6).
import { useState } from 'react';
import { useCommand } from '../data/command';
import { useView } from '../data/view';
import type { View } from '../gen/api';
import { date, t } from '../text';
import { Button } from '../ui/Button';
import { Choice } from '../ui/Choice';
import { ErrorLine } from '../ui/ErrorLine';
import { Panel } from '../ui/Panel';

export interface PlanPanelProps {
  isOpen: boolean;
  onOpenChange: (open: boolean) => void;
}

type Period = 'month' | 'season';

function state({ state, last_day }: View['plan']): string {
  return state === 'free' || !last_day ? t('plan.free') : t(`plan.${state}`, { date: date(last_day) });
}

function Plan({ view, onClose }: { view: View; onClose: () => void }) {
  const [period, setPeriod] = useState<Period>('month');
  const [isBought, setBought] = useState(false);
  const buy = useCommand('buyPlus');

  return (
    <Panel title={t('plan.title')} isOpen onClose={onClose}>
      <div className="stack">
        <p>
          <b>{state(view.plan)}</b>
        </p>
        <p>{t('plan.includes')}</p>
        {isBought ? (
          <p role="status">{t('plan.free_for_now')}</p>
        ) : (
          <>
            <Choice
              label={t('plan.whole_house')}
              options={(['month', 'season'] as const).map((value) => ({ value, label: t(`plan.${value}`) }))}
              value={period}
              onChange={setPeriod}
            />
            <ErrorLine error={buy.error} />
            <Button {...buy.button} onPress={async () => setBought(!!(await buy.send({ period })))}>
              {t('plan.buy')}
            </Button>
          </>
        )}
      </div>
    </Panel>
  );
}

export function PlanPanel({ isOpen, onOpenChange }: PlanPanelProps) {
  const { view } = useView();
  return isOpen && view ? <Plan view={view} onClose={() => onOpenChange(false)} /> : null;
}
