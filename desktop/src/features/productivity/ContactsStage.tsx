import { useCallback, useEffect, useState } from 'react';
import { Contact } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { ProductivityMetadataRail } from './ProductivityMetadataRail';
import {
  IndustrialFrame,
  ControlRail,
  CRTPanel,
  InstrumentStrip,
  AnalogGauge,
  ModuleCockpitLayout,
} from '../../components/industrial';

export interface ContactsStageProps {
  onAuditLogUpdated?: () => void;
}

export function ContactsStage({ onAuditLogUpdated }: ContactsStageProps) {
  const backend = getTauriBackend();
  const [contacts, setContacts] = useState<Contact[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [showArchived, setShowArchived] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [draft, setDraft] = useState({
    name: '',
    email: '',
    phone: '',
    company: '',
    notes: '',
  });

  const selectedContact = contacts.find((c) => c.id === selectedId) ?? null;

  const loadContacts = useCallback(async () => {
    const items = searchQuery.trim()
      ? await backend.searchContacts(searchQuery.trim(), showArchived)
      : await backend.listContacts(showArchived);
    setContacts(items);
    if (selectedId && !items.find((c) => c.id === selectedId)) {
      setSelectedId(items[0]?.id ?? null);
    }
  }, [backend, searchQuery, showArchived, selectedId]);

  useEffect(() => {
    loadContacts();
  }, [loadContacts]);

  useEffect(() => {
    if (selectedContact) {
      setDraft({
        name: selectedContact.name,
        email: selectedContact.email ?? '',
        phone: selectedContact.phone ?? '',
        company: selectedContact.company ?? '',
        notes: selectedContact.notes ?? '',
      });
    } else {
      setDraft({ name: '', email: '', phone: '', company: '', notes: '' });
    }
  }, [selectedContact?.id]);

  const handleCreate = async () => {
    const created = await backend.createContact({ name: 'New Contact' });
    await loadContacts();
    setSelectedId(created.id);
    await onAuditLogUpdated?.();
  };

  const handleSave = async () => {
    if (!selectedContact) return;
    await backend.updateContact(selectedContact.id, {
      name: draft.name,
      email: draft.email || null,
      phone: draft.phone || null,
      company: draft.company || null,
      notes: draft.notes || null,
    });
    await loadContacts();
    await onAuditLogUpdated?.();
  };

  const handleArchiveToggle = async () => {
    if (!selectedContact) return;
    if (selectedContact.archived) {
      await backend.unarchiveContact(selectedContact.id);
    } else {
      await backend.archiveContact(selectedContact.id);
    }
    await loadContacts();
    await onAuditLogUpdated?.();
  };

  const controlRailItems = contacts.map((contact, index) => ({
    id: contact.id,
    index: String(index + 1).padStart(2, '0'),
    icon: '👥',
    label: contact.name,
    status: contact.archived ? 'ARCHIVÉ' : 'ACTIF',
    archived: contact.archived,
    active: contact.id === selectedId,
    badge: contact.archived ? 'ARCHIVED' : undefined,
    onClick: () => setSelectedId(contact.id),
  }));

  const activeContactsCount = contacts.filter((c) => !c.archived).length;
  const filledFieldsCount = selectedContact
    ? [selectedContact.name, selectedContact.email, selectedContact.phone, selectedContact.company, selectedContact.notes].filter(Boolean).length
    : 0;

  return (
    <div className="productivity-stage" data-testid="contacts-stage">
      <IndustrialFrame
        testId="contacts-stage-frame"
        title="GAIA-OS · RÉPERTOIRE CONTACTS INDUSTRIEL"
        subtitle="CARNET D'ADRESSES LOCAL · SÉCURITÉ ZERO-LEAK · SQLITE WAL"
        serialBadge="CONTACT-SYS // OFFLINE"
        statusText="LOCAL SECURE"
        ariaLabel="Console Industrielle Contacts"
      >
        <ModuleCockpitLayout
          testId="contacts-stage-cockpit"
          leftRail={
            <aside className="productivity-list-panel" data-testid="contacts-list-panel">
              <ControlRail
                testId="contacts-stage-control-rail"
                title="REGISTRE CONTACTS"
                items={controlRailItems}
                headerAction={
                  <button
                    type="button"
                    className="btn-copper-primary btn-sm"
                    onClick={handleCreate}
                    aria-label="Create contact"
                  >
                    + NEW
                  </button>
                }
                searchBar={
                  <input
                    type="search"
                    className="copper-input productivity-search"
                    placeholder="Search contacts..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    aria-label="Search contacts"
                  />
                }
                filterSection={
                  <label className="productivity-toggle-row">
                    <input
                      type="checkbox"
                      data-testid="contacts-show-archived-toggle"
                      checked={showArchived}
                      onChange={(e) => setShowArchived(e.target.checked)}
                    />
                    <span>Show archived</span>
                  </label>
                }
                emptyStateText="No contacts available"
                ariaLabel="Liste des contacts"
              />
            </aside>
          }
          centerCockpit={
            <div className="industrial-center-column">
              <section className="productivity-editor-panel" data-testid="contacts-editor-panel">
                <CRTPanel
                  testId="contacts-stage-crt-panel"
                  title={selectedContact ? `FICHE CONTACT · ${selectedContact.name}` : 'FICHE CONTACT · VEILLE'}
                  status={selectedContact ? (selectedContact.archived ? 'ARCHIVÉ' : 'ÉDITION ACTIVE') : 'EN ATTENTE'}
                  headerAction={
                    selectedContact && (
                      <div className="productivity-editor-actions">
                        <button
                          type="button"
                          className="btn-copper-secondary btn-sm"
                          onClick={handleSave}
                        >
                          SAVE
                        </button>
                        {selectedContact.archived ? (
                          <button
                            type="button"
                            className="btn-copper-secondary btn-sm"
                            data-testid="contacts-unarchive-btn"
                            aria-label="Unarchive contact"
                            onClick={handleArchiveToggle}
                          >
                            UNARCHIVE
                          </button>
                        ) : (
                          <button
                            type="button"
                            className="btn-copper-secondary btn-sm"
                            data-testid="contacts-archive-btn"
                            aria-label="Archive contact"
                            onClick={handleArchiveToggle}
                          >
                            ARCHIVE
                          </button>
                        )}
                      </div>
                    )
                  }
                >
                  {selectedContact ? (
                    <div className="productivity-form-grid industrial-editor-form">
                      <label className="form-group">
                        <span className="form-label">NAME</span>
                        <input
                          className="copper-input"
                          value={draft.name}
                          onChange={(e) => setDraft({ ...draft, name: e.target.value })}
                        />
                      </label>
                      <label className="form-group">
                        <span className="form-label">EMAIL</span>
                        <input
                          className="copper-input"
                          value={draft.email}
                          onChange={(e) => setDraft({ ...draft, email: e.target.value })}
                        />
                      </label>
                      <label className="form-group">
                        <span className="form-label">PHONE</span>
                        <input
                          className="copper-input"
                          value={draft.phone}
                          onChange={(e) => setDraft({ ...draft, phone: e.target.value })}
                        />
                      </label>
                      <label className="form-group">
                        <span className="form-label">COMPANY</span>
                        <input
                          className="copper-input"
                          value={draft.company}
                          onChange={(e) => setDraft({ ...draft, company: e.target.value })}
                        />
                      </label>
                      <label className="form-group form-group-full">
                        <span className="form-label">NOTES</span>
                        <textarea
                          className="copper-input"
                          value={draft.notes}
                          onChange={(e) => setDraft({ ...draft, notes: e.target.value })}
                        />
                      </label>
                    </div>
                  ) : (
                    <div className="productivity-empty-state">
                      <span>Select or create a contact</span>
                    </div>
                  )}
                </CRTPanel>
              </section>

              {/* Lower Instrument Strip */}
              <InstrumentStrip
                testId="contacts-stage-instrument-strip"
                ariaLabel="Bandeau de télémétrie des contacts"
                items={[
                  {
                    id: 'contacts-telemetry-total',
                    label: 'TOTAL CONTACTS',
                    badge: `${contacts.length} ENREGISTRÉS`,
                    content: (
                      <div className="telemetry-readout mono">
                        <span>ACTIFS : {activeContactsCount}</span>
                        <span>ARCHIVÉS : {contacts.length - activeContactsCount}</span>
                      </div>
                    ),
                  },
                  {
                    id: 'contacts-telemetry-identity',
                    label: 'CHAMPS RENSEIGNÉS',
                    badge: 'PROFIL',
                    content: (
                      <div className="telemetry-readout mono">
                        <span>COMPLÉTUDE : {filledFieldsCount}/5</span>
                        <span>SCELLÉ LOCAL</span>
                      </div>
                    ),
                  },
                  {
                    id: 'contacts-telemetry-storage',
                    label: 'CONFIDENTIALITÉ',
                    badge: 'TRUST=0',
                    content: (
                      <div className="telemetry-readout mono text-copper">
                        <span>STOCKAGE ISOLÉ</span>
                        <span>CARNET LOCAL</span>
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
                testId="contacts-metadata-rail"
                title="CONTACT INSPECTOR"
                archived={selectedContact?.archived ?? false}
                fields={
                  selectedContact
                    ? [
                        { label: 'ID', value: selectedContact.id },
                        { label: 'CREATED', value: selectedContact.created_at },
                        { label: 'UPDATED', value: selectedContact.updated_at },
                        { label: 'TAGS', value: selectedContact.tags.join(', ') || '—' },
                      ]
                    : [{ label: 'STATUS', value: 'No contact selected' }]
                }
              />
              <div className="industrial-gauge-sidebar">
                <AnalogGauge
                  testId="contacts-stage-gauge"
                  label="COMPLÉTUDE"
                  value={Math.round((filledFieldsCount / 5) * 100)}
                  min={0}
                  max={100}
                  unit="%"
                  captionText={`${filledFieldsCount}/5 CHAMPS`}
                />
              </div>
            </div>
          }
        />
      </IndustrialFrame>
    </div>
  );
}
