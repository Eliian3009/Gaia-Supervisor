export interface AnalogVUWidgetProps {
  label: string;
  value: number;
  min?: number;
  max?: number;
  unit?: string;
  variant?: 'copper' | 'amber' | 'emerald';
}

export function AnalogVUWidget({
  label,
  value,
  min = 0,
  max = 100,
  unit = '%',
  variant = 'copper',
}: AnalogVUWidgetProps) {
  const percentage = Math.min(100, Math.max(0, ((value - min) / (max - min)) * 100));
  // Map 0-100% to -45deg to +45deg needle rotation
  const needleRotation = -45 + (percentage / 100) * 90;

  return (
    <div
      className={`analog-vu-widget variant-${variant}`}
      role="meter"
      aria-label={label}
      aria-valuenow={value}
      aria-valuemin={min}
      aria-valuemax={max}
      data-testid="analog-vu-widget"
    >
      <div className="vu-dial-plate">
        <div className="vu-scale-arc">
          <div className="vu-scale-ticks" />
        </div>
        <div
          className="vu-needle"
          style={{ transform: `rotate(${needleRotation}deg)` }}
          aria-hidden="true"
        />
        <div className="vu-pivot" aria-hidden="true" />
      </div>

      <div className="vu-readout">
        <span className="vu-label">{label}</span>
        <span className="vu-value">
          {value}
          {unit}
        </span>
      </div>
    </div>
  );
}
