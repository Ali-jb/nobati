import { useEffect, useRef } from 'react';
import { Slider as AriaSlider, Label, SliderThumb, SliderTrack } from 'react-aria-components';

interface Props {
  /** Read by screen readers only; the screen's title shows the question. */
  label: string;
  value: number;
  onChange: (value: number) => void;
  step?: number;
  /** How a value is read aloud. */
  valueText: (value: number) => string;
  /** The words at both ends: at 0 (right) and at 100 (left). */
  ends: [string, string];
}

export function Slider({ label, value, onChange, step = 5, valueText, ends }: Props) {
  const input = useRef<HTMLInputElement>(null);
  // React Aria reads the plain number; we want the percent sign where SCREEN-5 puts it.
  useEffect(() => {
    input.current?.setAttribute('aria-valuetext', valueText(value));
  });
  return (
    <>
      <AriaSlider
        className="range"
        value={value}
        onChange={(next) => onChange(next as number)}
        minValue={0}
        maxValue={100}
        step={step}
      >
        <Label className="sr">{label}</Label>
        <SliderTrack className="range-track">
          {({ state }) => (
            <>
              <i className="range-rail">
                <i style={{ inlineSize: `${state.getThumbPercent(0) * 100}%` }} />
              </i>
              <SliderThumb className="range-thumb" inputRef={input} />
            </>
          )}
        </SliderTrack>
      </AriaSlider>
      <p className="ends">
        <small>{ends[0]}</small>
        <small>{ends[1]}</small>
      </p>
    </>
  );
}
