export interface AnalogGaugeProps {
  testId?: string;
  label: string;
  value: number;
  min?: number;
  max?: number;
  unit?: string;
  variant?: 'copper' | 'amber' | 'emerald';
  className?: string;
  captionText?: string;
}

export function AnalogGauge({
  testId = 'industrial-analog-gauge',
  label,
  value,
  min = 0,
  max = 100,
  unit = '%',
  variant = 'copper',
  className = '',
  captionText,
}: AnalogGaugeProps) {
  const percentage = Math.min(100, Math.max(0, ((value - min) / (max - min)) * 100));
  // Needle sweep from -45deg to +45deg
  const needleRotation = -45 + (percentage / 100) * 90;

  return (
    <div
      data-testid={testId}
      className={`analog-gauge-unit industrial-analog-gauge variant-${variant} ${className}`.trim()}
      role="meter"
      aria-label={label}
      aria-valuenow={value}
      aria-valuemin={min}
      aria-valuemax={max}
    >
      <div className="gauge-frame">
        <div className="gauge-dial-arc">
          <div
            className="gauge-needle"
            style={{ transform: `rotate(${needleRotation}deg)` }}
            aria-hidden="true"
          />
          <div className="gauge-pivot" aria-hidden="true" />
        </div>
      </div>
      <div className="gauge-caption mono">
        <span className="gauge-name">{label}</span>
        <span className="gauge-numeric text-copper">
          {captionText || `${value}${unit}`}
        </span>
      </div>
    </div>
  );
}
