import { useCallback, useEffect, useMemo, useState } from 'react';
import { AgendaEvent } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { ProductivityMetadataRail } from './ProductivityMetadataRail';

export interface AgendaStageProps {
  onAuditLogUpdated?: () => void;
}

function formatMonthYear(date: Date): string {
  return date.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
}

function toDateKey(iso: string): string {
  return iso.slice(0, 10);
}

export function AgendaStage({ onAuditLogUpdated }: AgendaStageProps) {
  const backend = getTauriBackend();
  const [events, setEvents] = useState<AgendaEvent[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [showArchived, setShowArchived] = useState(false);
  const [viewDate, setViewDate] = useState(() => new Date());
  const [selectedDay, setSelectedDay] = useState(() => toDateKey(new Date().toISOString()));
  const [draft, setDraft] = useState({
    title: '',
    description: '',
    location: '',
    start_time: '',
    end_time: '',
    all_day: false,
  });

  const selectedEvent = events.find((e) => e.id === selectedId) ?? null;

  const loadEvents = useCallback(async () => {
    const items = await backend.listEvents(showArchived);
    setEvents(items);
    if (selectedId && !items.find((e) => e.id === selectedId)) {
      setSelectedId(items[0]?.id ?? null);
    }
  }, [backend, showArchived, selectedId]);

  useEffect(() => {
    loadEvents();
  }, [loadEvents]);

  useEffect(() => {
    if (selectedEvent) {
      setDraft({
        title: selectedEvent.title,
        description: selectedEvent.description ?? '',
        location: selectedEvent.location ?? '',
        start_time: selectedEvent.start_time,
        end_time: selectedEvent.end_time ?? '',
        all_day: selectedEvent.all_day,
      });
    }
  }, [selectedEvent?.id]);

  const dayEvents = useMemo(
    () => events.filter((e) => toDateKey(e.start_time) === selectedDay),
    [events, selectedDay]
  );

  const calendarDays = useMemo(() => {
    const year = viewDate.getFullYear();
    const month = viewDate.getMonth();
    const firstDay = new Date(year, month, 1);
    const lastDay = new Date(year, month + 1, 0);
    const days: { key: string; label: number; hasEvents: boolean }[] = [];
    for (let d = 1; d <= lastDay.getDate(); d += 1) {
      const date = new Date(year, month, d);
      const key = toDateKey(date.toISOString());
      days.push({
        key,
        label: d,
        hasEvents: events.some((e) => toDateKey(e.start_time) === key),
      });
    }
    return { firstWeekday: firstDay.getDay(), days };
  }, [viewDate, events]);

  const handleCreate = async () => {
    const start = `${selectedDay}T09:00:00.000Z`;
    const created = await backend.createEvent({
      title: 'New Event',
      start_time: start,
    });
    await loadEvents();
    setSelectedId(created.id);
    await onAuditLogUpdated?.();
  };

  const handleSave = async () => {
    if (!selectedEvent) return;
    await backend.updateEvent(selectedEvent.id, {
      title: draft.title,
      description: draft.description || null,
      location: draft.location || null,
      start_time: draft.start_time,
      end_time: draft.end_time || null,
      all_day: draft.all_day,
    });
    await loadEvents();
    await onAuditLogUpdated?.();
  };

  const handleArchiveToggle = async () => {
    if (!selectedEvent) return;
    if (selectedEvent.archived) {
      await backend.unarchiveEvent(selectedEvent.id);
    } else {
      await backend.archiveEvent(selectedEvent.id);
    }
    await loadEvents();
    await onAuditLogUpdated?.();
  };

  const shiftMonth = (delta: number) => {
    setViewDate((prev) => new Date(prev.getFullYear(), prev.getMonth() + delta, 1));
  };

  return (
    <div className="productivity-stage" data-testid="agenda-stage">
      <aside className="productivity-list-panel" data-testid="agenda-calendar-nav">
        <div className="productivity-panel-header">
          <span className="productivity-panel-title">AGENDA</span>
          <button type="button" className="btn-copper-primary btn-sm" onClick={handleCreate}>
            + EVENT
          </button>
        </div>
        <div className="agenda-month-nav">
          <button type="button" className="btn-copper-secondary btn-sm" onClick={() => shiftMonth(-1)}>
            ◀
          </button>
          <span className="agenda-month-label">{formatMonthYear(viewDate)}</span>
          <button type="button" className="btn-copper-secondary btn-sm" onClick={() => shiftMonth(1)}>
            ▶
          </button>
        </div>
        <label className="productivity-toggle-row">
          <input
            type="checkbox"
            data-testid="agenda-show-archived-toggle"
            checked={showArchived}
            onChange={(e) => setShowArchived(e.target.checked)}
          />
          <span>Show archived</span>
        </label>
        <div className="agenda-calendar-grid" role="grid" aria-label="Calendar days">
          {Array.from({ length: calendarDays.firstWeekday }).map((_, i) => (
            <span key={`pad-${i}`} className="agenda-day-pad" />
          ))}
          {calendarDays.days.map((day) => (
            <button
              key={day.key}
              type="button"
              className={`agenda-day-cell ${day.key === selectedDay ? 'active' : ''} ${day.hasEvents ? 'has-events' : ''}`}
              onClick={() => setSelectedDay(day.key)}
            >
              {day.label}
            </button>
          ))}
        </div>
      </aside>

      <section className="productivity-editor-panel agenda-grid-panel" data-testid="agenda-event-grid">
        <div className="productivity-editor-toolbar">
          <span className="productivity-editor-label">EVENTS · {selectedDay}</span>
        </div>
        <ul className="agenda-event-list">
          {dayEvents.map((event) => (
            <li key={event.id}>
              <button
                type="button"
                className={`agenda-event-card ${event.id === selectedId ? 'active' : ''} ${event.archived ? 'archived' : ''}`}
                onClick={() => setSelectedId(event.id)}
              >
                <span className="event-time mono">{event.start_time.slice(11, 16)}</span>
                <span className="event-title">{event.title}</span>
                {event.archived && <span className="item-badge">ARCHIVED</span>}
              </button>
            </li>
          ))}
          {dayEvents.length === 0 && (
            <li className="productivity-empty-state inline">No events for this day</li>
          )}
        </ul>
        {selectedEvent && (
          <div className="agenda-inline-editor">
            <div className="productivity-editor-actions">
              <button type="button" className="btn-copper-secondary btn-sm" onClick={handleSave}>
                SAVE
              </button>
              {selectedEvent.archived ? (
                <button
                  type="button"
                  className="btn-copper-secondary btn-sm"
                  data-testid="agenda-unarchive-btn"
                  aria-label="Unarchive event"
                  onClick={handleArchiveToggle}
                >
                  UNARCHIVE
                </button>
              ) : (
                <button
                  type="button"
                  className="btn-copper-secondary btn-sm"
                  data-testid="agenda-archive-btn"
                  aria-label="Archive event"
                  onClick={handleArchiveToggle}
                >
                  ARCHIVE
                </button>
              )}
            </div>
            <div className="productivity-form-grid">
              <label className="form-group form-group-full">
                <span className="form-label">TITLE</span>
                <input
                  className="copper-input"
                  value={draft.title}
                  onChange={(e) => setDraft({ ...draft, title: e.target.value })}
                />
              </label>
              <label className="form-group">
                <span className="form-label">START</span>
                <input
                  className="copper-input mono"
                  value={draft.start_time}
                  onChange={(e) => setDraft({ ...draft, start_time: e.target.value })}
                />
              </label>
              <label className="form-group">
                <span className="form-label">END</span>
                <input
                  className="copper-input mono"
                  value={draft.end_time}
                  onChange={(e) => setDraft({ ...draft, end_time: e.target.value })}
                />
              </label>
              <label className="form-group form-group-full">
                <span className="form-label">LOCATION</span>
                <input
                  className="copper-input"
                  value={draft.location}
                  onChange={(e) => setDraft({ ...draft, location: e.target.value })}
                />
              </label>
              <label className="form-group form-group-full">
                <span className="form-label">DESCRIPTION</span>
                <textarea
                  className="copper-input"
                  value={draft.description}
                  onChange={(e) => setDraft({ ...draft, description: e.target.value })}
                />
              </label>
            </div>
          </div>
        )}
      </section>

      <ProductivityMetadataRail
        testId="agenda-event-inspector"
        title="EVENT INSPECTOR"
        archived={selectedEvent?.archived ?? false}
        fields={
          selectedEvent
            ? [
                { label: 'ID', value: selectedEvent.id },
                { label: 'START', value: selectedEvent.start_time },
                { label: 'END', value: selectedEvent.end_time ?? '—' },
                { label: 'ALL DAY', value: selectedEvent.all_day ? 'YES' : 'NO' },
                { label: 'TAGS', value: selectedEvent.tags.join(', ') || '—' },
              ]
            : [{ label: 'STATUS', value: 'No event selected' }]
        }
      />
    </div>
  );
}
