import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { AnalogVUWidget } from '../components/copper-console/AnalogVUWidget';
import { CRTScreenWidget } from '../components/copper-console/CRTScreenWidget';
import { Trust0StatusWidget } from '../components/copper-console/Trust0StatusWidget';

describe('Copper Console Supplementary CRT & Analog Widgets', () => {
  it('renders Analog VU widget with readable accessible ARIA text', () => {
    render(<AnalogVUWidget label="System Load" value={65} min={0} max={100} unit="%" />);

    // Check accessible role and value
    const meter = screen.getByRole('meter', { name: /system load/i });
    expect(meter).toBeInTheDocument();
    expect(meter).toHaveAttribute('aria-valuenow', '65');
    expect(meter).toHaveAttribute('aria-valuemin', '0');
    expect(meter).toHaveAttribute('aria-valuemax', '100');

    // Text representation is always rendered alongside visual needle/analog bars
    expect(screen.getByText('65%')).toBeInTheDocument();
    expect(screen.getByText('System Load')).toBeInTheDocument();
  });

  it('renders CRT Screen widget with scanlines and accessible content', () => {
    render(
      <CRTScreenWidget title="OS Monitor" status="ONLINE">
        <div>Active Tasks: 4</div>
      </CRTScreenWidget>
    );

    const crt = screen.getByTestId('crt-screen-widget');
    expect(crt).toBeInTheDocument();
    expect(screen.getByText('OS Monitor')).toBeInTheDocument();
    expect(screen.getByText('ONLINE')).toBeInTheDocument();
    expect(screen.getByText('Active Tasks: 4')).toBeInTheDocument();
  });

  it('renders Trust=0 Status widget with distinct visual LED and accessible text', () => {
    render(<Trust0StatusWidget active={true} pendingDraftsCount={0} mode="strict" />);

    const widget = screen.getByTestId('trust0-status-widget');
    expect(widget).toBeInTheDocument();
    expect(screen.getByText(/Trust=0 Authority/i)).toBeInTheDocument();
    expect(screen.getByText(/Enforced/i)).toBeInTheDocument();
    expect(screen.getByText(/Zero Untrusted Sends/i)).toBeInTheDocument();
  });
});
