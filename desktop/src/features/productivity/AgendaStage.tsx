import { useCallback, useEffect, useMemo, useState } from 'react';
import { AgendaEvent } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { ProductivityMetadataRail } from './ProductivityMetadataRail';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  InstrumentStrip,
  AnalogGauge,
  ModuleCockpitLayout,
  OperationNotice,
} from '../../components/industrial';

export interface AgendaStageProps {
  onAuditLogUpdated?: () => void;
}

function formatMonthYear(date: Date): string {
  return date.toLocaleDateString('fr-FR', { month: 'long', year: 'numeric' });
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
  const [error, setError] = useState<string | null>(null);
  const [reminders, setReminders] = useState<{ eventId: string; minutes: number }[]>(() => {
    try {
      const stored = localStorage.getItem('gaia.agenda.reminders');
      const parsed: unknown = stored ? JSON.parse(stored) : [];
      return Array.isArray(parsed)
        ? parsed.filter(
            (item): item is { eventId: string; minutes: number } =>
              typeof item === 'object' && item !== null &&
              typeof item.eventId === 'string' && typeof item.minutes === 'number'
          )
        : [];
    } catch {
      return [];
    }
  });
  const [reminderNotice, setReminderNotice] = useState<string | null>(null);

  const selectedEvent = events.find((e) => e.id === selectedId) ?? null;

  const loadEvents = useCallback(async () => {
    try {
      const items = await backend.listEvents(showArchived);
      setEvents(items);
      if (selectedId && !items.find((e) => e.id === selectedId)) setSelectedId(items[0]?.id ?? null);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  }, [backend, showArchived, selectedId]);

  useEffect(() => {
    loadEvents();
  }, [loadEvents]);

  useEffect(() => {
    try {
      if (typeof window !== 'undefined' && window.localStorage) {
        window.localStorage.setItem('gaia.agenda.reminders', JSON.stringify(reminders));
      }
    } catch {
      // Storage can be unavailable in a restricted webview or test environment.
    }
  }, [reminders]);

  useEffect(() => {
    const timers = reminders.flatMap((reminder) => {
      const event = events.find((item) => item.id === reminder.eventId);
      if (!event) return [];
      const delay = Date.parse(event.start_time) - Date.now() - reminder.minutes * 60_000;
      if (delay <= 0 || delay > 2_147_483_647) return [];
      return [window.setTimeout(() => {
        setReminderNotice(`Rappel : « ${event.title} » commence dans ${reminder.minutes} min.`);
      }, delay)];
    });
    return () => timers.forEach((timer) => window.clearTimeout(timer));
  }, [events, reminders]);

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
    try {
      setError(null);
      const created = await backend.createEvent({ title: 'New Event', start_time: `${selectedDay}T09:00:00.000Z` });
      await loadEvents();
      setSelectedId(created.id);
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleSave = async () => {
    if (!selectedEvent) return;
    try {
      setError(null);
      await backend.updateEvent(selectedEvent.id, { title: draft.title, description: draft.description || null, location: draft.location || null, start_time: draft.start_time, end_time: draft.end_time || null, all_day: draft.all_day });
      await loadEvents();
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleArchiveToggle = async () => {
    if (!selectedEvent) return;
    try {
      setError(null);
      if (selectedEvent.archived) await backend.unarchiveEvent(selectedEvent.id);
      else await backend.archiveEvent(selectedEvent.id);
      await loadEvents();
      await onAuditLogUpdated?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleReminderToggle = () => {
    if (!selectedEvent) return;
    const existing = reminders.find((reminder) => reminder.eventId === selectedEvent.id);
    if (existing) {
      setReminders((current) => current.filter((reminder) => reminder.eventId !== selectedEvent.id));
      setReminderNotice('Rappel local désactivé.');
      return;
    }
    const start = Date.parse(selectedEvent.start_time);
    if (!Number.isFinite(start) || start <= Date.now()) {
      setError('Un rappel doit être placé sur un événement futur.');
      return;
    }
    setReminders((current) => [...current, { eventId: selectedEvent.id, minutes: 15 }]);
    setReminderNotice('Rappel local programmé 15 min avant l’événement.');
  };

  const shiftMonth = (delta: number) => {
    setViewDate((prev) => new Date(prev.getFullYear(), prev.getMonth() + delta, 1));
  };

  // Create control rail items from current day events or all events
  const controlRailItems = (dayEvents.length > 0 ? dayEvents : events).map((event, index) => ({
    id: event.id,
    index: String(index + 1).padStart(2, '0'),
    icon: '📅',
    label: event.title,
    status: event.start_time.slice(11, 16),
    archived: event.archived,
    active: event.id === selectedId,
    badge: event.archived ? 'ARCHIVED' : undefined,
    onClick: () => {
      setSelectedId(event.id);
      setSelectedDay(toDateKey(event.start_time));
    },
  }));

  const activeEventsCount = events.filter((e) => !e.archived).length;

  return (
    <div className="productivity-stage" data-testid="agenda-stage">
      <IndustrialFrame
        testId="agenda-stage-frame"
        title="GAIA-OS · AGENDA & CALENDRIER INDUSTRIEL"
        subtitle="CHRONOLOGIE LOCALE · SANS SYNCHRO CLOUD NON AUTORISÉE · SQLITE"
        serialBadge="AGENDA-SYS // OFFLINE"
        statusText="LOCAL SECURE"
        ariaLabel="Console Industrielle Agenda"
      >
        <ModuleCockpitLayout
          testId="agenda-stage-cockpit"
          leftRail={
            <aside className="productivity-list-panel" data-testid="agenda-calendar-nav">
              <ControlRail
                testId="agenda-stage-control-rail"
                title="CALENDRIER · ÉVÉNEMENTS"
                items={controlRailItems}
                headerAction={
                  <button
                    type="button"
                    className="btn-copper-primary btn-sm"
                    onClick={handleCreate}
                    aria-label="Créer un événement"
                  >
                    + EVENT
                  </button>
                }
                searchBar={
                  <div className="agenda-month-nav">
                    <button
                      type="button"
                      className="btn-copper-secondary btn-sm"
                      onClick={() => shiftMonth(-1)}
                      aria-label="Mois précédent"
                    >
                      ◀
                    </button>
                    <span className="agenda-month-label">{formatMonthYear(viewDate)}</span>
                    <button
                      type="button"
                      className="btn-copper-secondary btn-sm"
                      onClick={() => shiftMonth(1)}
                      aria-label="Mois suivant"
                    >
                      ▶
                    </button>
                  </div>
                }
                filterSection={
                  <>
                    <label className="productivity-toggle-row">
                      <input
                        type="checkbox"
                        data-testid="agenda-show-archived-toggle"
                        checked={showArchived}
                        onChange={(e) => setShowArchived(e.target.checked)}
                      />
                      <span>Afficher les archives</span>
                    </label>
                    <div className="agenda-calendar-grid" role="grid" aria-label="Jours du calendrier">
                      {Array.from({ length: calendarDays.firstWeekday }).map((_, i) => (
                        <span key={`pad-${i}`} className="agenda-day-pad" />
                      ))}
                      {calendarDays.days.map((day) => (
                        <button
                          key={day.key}
                          type="button"
                          className={`agenda-day-cell ${day.key === selectedDay ? 'active' : ''} ${day.hasEvents ? 'has-events' : ''}`}
                          onClick={() => setSelectedDay(day.key)}
                          aria-label={`Jour ${day.label}`}
                        >
                          {day.label}
                        </button>
                      ))}
                    </div>
                  </>
                }
                emptyStateText="Aucun événement pour cette sélection"
                ariaLabel="Liste et calendrier des événements"
              />
            </aside>
          }
          centerCockpit={
            <div className="industrial-center-column">
              <section className="productivity-editor-panel agenda-grid-panel" data-testid="agenda-event-grid">
                <CRTPanel
                  testId="agenda-stage-crt-panel"
                  title={`ÉCRAN PLANNING · ${selectedDay}`}
                  status={selectedEvent ? (selectedEvent.archived ? 'ARCHIVÉ' : 'ÉVÉNEMENT SÉLECTIONNÉ') : 'SÉLECTION JOUR'}
                  headerAction={
                    selectedEvent && (
                      <div className="productivity-editor-actions">
                        <button
                          type="button"
                          className="btn-copper-secondary btn-sm"
                          onClick={handleSave}
                        >
                          SAVE
                        </button>
                        <button
                          type="button"
                          className="btn-copper-secondary btn-sm"
                          data-testid="agenda-reminder-btn"
                          onClick={handleReminderToggle}
                        >
                          {reminders.some((reminder) => reminder.eventId === selectedEvent.id) ? 'RAPPEL ON' : 'RAPPEL 15 MIN'}
                        </button>
                        {selectedEvent.archived ? (
                          <button
                            type="button"
                            className="btn-copper-secondary btn-sm"
                            data-testid="agenda-unarchive-btn"
                            aria-label="Désarchiver l'événement"
                            onClick={handleArchiveToggle}
                          >
                            UNARCHIVE
                          </button>
                        ) : (
                          <button
                            type="button"
                            className="btn-copper-secondary btn-sm"
                            data-testid="agenda-archive-btn"
                            aria-label="Archiver l'événement"
                            onClick={handleArchiveToggle}
                          >
                            ARCHIVE
                          </button>
                        )}
                      </div>
                    )
                  }
                >
                  {error && <OperationNotice testId="agenda-error" message={`Opération impossible : ${error}`} onRetry={loadEvents} />}
                  {reminderNotice && (
                    <OperationNotice
                      testId="agenda-reminder-notice"
                      kind="info"
                      message={`${reminderNotice} Actif tant que Gaia reste ouverte.`}
                    />
                  )}
                  <div className="industrial-module-editor-wrap">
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
                        <li className="productivity-empty-state inline">Aucun événement pour ce jour</li>
                      )}
                    </ul>

                    {selectedEvent && (
                      <div className="agenda-inline-editor industrial-editor-form">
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
                  </div>
                </CRTPanel>
              </section>

              {/* Lower Instrument Strip */}
              <InstrumentStrip
                testId="agenda-stage-instrument-strip"
                ariaLabel="Bandeau de télémétrie de l'agenda"
                items={[
                  {
                    id: 'agenda-telemetry-total',
                    label: 'TOTAL ÉVÉNEMENTS',
                    badge: `${events.length} ENREGISTRÉS`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>ACTIFS : {activeEventsCount}</span>
                        <span>CE JOUR : {dayEvents.length}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'agenda-telemetry-status',
                    label: 'SYNCHRONISATION',
                    badge: 'OFFLINE',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>HORLOGE LOCALE</span>
                        <span>ZÉRO COMPTE CLOUD</span>
                      </div>
                    ),
                  },
                  {
                    id: 'agenda-telemetry-date',
                    label: 'DATE SÉLECTIONNÉE',
                    badge: 'ISO-8601',
                    content: (
                      <div className="telemetry-readout mono">
                        <span>{selectedDay}</span>
                        <span>{formatMonthYear(viewDate)}</span>
                      </div>
                    ),
                  },
                ]}
              />
            </div>
          }
          rightInspector={
            <div className="industrial-inspector-zone">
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
                        { label: 'RAPPEL LOCAL', value: reminders.some((reminder) => reminder.eventId === selectedEvent.id) ? '15 MIN AVANT' : 'DÉSACTIVÉ' },
                        { label: 'TAGS', value: selectedEvent.tags.join(', ') || '—' },
                      ]
                    : [{ label: 'ÉTAT', value: 'Aucun événement sélectionné' }]
                }
              />
              <div className="industrial-gauge-sidebar">
                <AnalogGauge
                  testId="agenda-stage-gauge"
                  label="DENSITÉ JOUR"
                  value={Math.min(100, dayEvents.length * 20)}
                  min={0}
                  max={100}
                  unit="%"
                  captionText={`${dayEvents.length} ÉVÉNEMENTS`}
                />
              </div>
            </div>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
