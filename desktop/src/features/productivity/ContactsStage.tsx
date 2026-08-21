import { useCallback, useEffect, useState } from 'react';
import { Contact } from '../../types';
import { getTauriBackend } from '../../services/tauri';
import { ProductivityMetadataRail } from './ProductivityMetadataRail';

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

  return (
    <div className="productivity-stage" data-testid="contacts-stage">
      <aside className="productivity-list-panel" data-testid="contacts-list-panel">
        <div className="productivity-panel-header">
          <span className="productivity-panel-title">CONTACTS</span>
          <button type="button" className="btn-copper-primary btn-sm" onClick={handleCreate}>
            + NEW
          </button>
        </div>
        <input
          type="search"
          className="copper-input productivity-search"
          placeholder="Search contacts..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          aria-label="Search contacts"
        />
        <label className="productivity-toggle-row">
          <input
            type="checkbox"
            data-testid="contacts-show-archived-toggle"
            checked={showArchived}
            onChange={(e) => setShowArchived(e.target.checked)}
          />
          <span>Show archived</span>
        </label>
        <ul className="productivity-item-list">
          {contacts.map((contact) => (
            <li key={contact.id}>
              <button
                type="button"
                className={`productivity-list-item ${contact.id === selectedId ? 'active' : ''} ${contact.archived ? 'archived' : ''}`}
                onClick={() => setSelectedId(contact.id)}
              >
                <span className="item-title">{contact.name}</span>
                {contact.archived && <span className="item-badge">ARCHIVED</span>}
              </button>
            </li>
          ))}
        </ul>
      </aside>

      <section className="productivity-editor-panel" data-testid="contacts-editor-panel">
        {selectedContact ? (
          <>
            <div className="productivity-editor-toolbar">
              <span className="productivity-editor-label">CONTACT EDITOR</span>
              <div className="productivity-editor-actions">
                <button type="button" className="btn-copper-secondary btn-sm" onClick={handleSave}>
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
            </div>
            <div className="productivity-form-grid">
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
          </>
        ) : (
          <div className="productivity-empty-state">
            <span>Select or create a contact</span>
          </div>
        )}
      </section>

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
    </div>
  );
}
