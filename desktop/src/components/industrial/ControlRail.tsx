import type { ReactNode } from 'react';

export interface ControlRailItem {
  id: string;
  index: string;
  icon?: string;
  label: string;
  status?: string;
  archived?: boolean;
  disabled?: boolean;
  active?: boolean;
  onClick?: () => void;
  badge?: string;
}

export interface ControlRailProps {
  testId?: string;
  title: string;
  items: ControlRailItem[];
  headerAction?: ReactNode;
  searchBar?: ReactNode;
  filterSection?: ReactNode;
  footerAction?: ReactNode;
  className?: string;
  ariaLabel?: string;
  emptyStateText?: string;
}

export function ControlRail({
  testId = 'industrial-control-rail',
  title,
  items,
  headerAction,
  searchBar,
  filterSection,
  footerAction,
  className = '',
  ariaLabel,
  emptyStateText = 'Aucun élément disponible',
}: ControlRailProps) {
  return (
    <nav
      data-testid={testId}
      className={`industrial-control-rail ${className}`.trim()}
      aria-label={ariaLabel || title}
    >
      <div className="control-rail-header">
        <div className="control-rail-title-wrap">
          <span className="control-rail-led" aria-hidden="true" />
          <span className="control-rail-title">{title}</span>
        </div>
        {headerAction && <div className="control-rail-header-action">{headerAction}</div>}
      </div>

      {searchBar && <div className="control-rail-search-wrap">{searchBar}</div>}
      {filterSection && <div className="control-rail-filter-wrap">{filterSection}</div>}

      <div className="control-rail-items-container" role="list">
        {items.length === 0 ? (
          <div className="control-rail-empty-state">{emptyStateText}</div>
        ) : (
          items.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`control-rail-item ${item.active ? 'active' : ''} ${item.archived ? 'archived' : ''} ${item.disabled ? 'disabled' : ''}`}
              data-testid={`control-rail-item-${item.id}`}
              onClick={item.onClick}
              disabled={item.disabled || !item.onClick}
              aria-label={`${item.index} ${item.label}${item.status ? ` - ${item.status}` : ''}`}
            >
              <div className="control-rail-item-left">
                <span className="control-rail-item-index mono">{item.index}</span>
                {item.icon && (
                  <span className="control-rail-item-icon" aria-hidden="true">
                    {item.icon}
                  </span>
                )}
                <span className="control-rail-item-label">{item.label}</span>
              </div>
              <div className="control-rail-item-right">
                {item.badge && <span className="control-rail-badge">{item.badge}</span>}
                {item.status && <span className="control-rail-item-status mono">{item.status}</span>}
              </div>
            </button>
          ))
        )}
      </div>

      {footerAction && <div className="control-rail-footer-wrap">{footerAction}</div>}
    </nav>
  );
}
