export interface OperationNoticeProps {
  testId?: string;
  kind?: 'error' | 'success' | 'info';
  message: string;
  onRetry?: () => void;
}

export function OperationNotice({
  testId = 'operation-notice',
  kind = 'error',
  message,
  onRetry,
}: OperationNoticeProps) {
  return (
    <div className={`operation-notice operation-notice-${kind}`} role={kind === 'error' ? 'alert' : 'status'} data-testid={testId}>
      <span>{kind === 'error' ? '⚠' : kind === 'success' ? '✓' : '•'} {message}</span>
      {onRetry && (
        <button type="button" className="btn-copper-secondary btn-xs" onClick={onRetry}>
          RÉESSAYER
        </button>
      )}
    </div>
  );
}
