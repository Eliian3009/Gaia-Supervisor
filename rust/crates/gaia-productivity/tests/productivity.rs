use gaia_audit::AuditLogger;
use gaia_productivity::types::*;
use gaia_productivity::ProductivityDb;

#[test]
fn test_notes_crud_search_and_reversible_archive() {
    let audit_logger = AuditLogger::in_memory().expect("in-memory audit logger");
    let db = ProductivityDb::in_memory()
        .expect("in-memory db")
        .with_audit_logger(audit_logger.clone());

    // 1. Create Note
    let note = db
        .create_note(CreateNoteInput {
            title: "Gaia Architecture Notes".to_string(),
            content: "Offline-first copper console architecture with SQLite storage.".to_string(),
            tags: Some(vec!["rust".to_string(), "tauri".to_string()]),
        })
        .expect("create note");

    assert_eq!(note.title, "Gaia Architecture Notes");
    assert_eq!(note.tags, vec!["rust", "tauri"]);
    assert!(!note.archived);

    // 2. Read Note
    let fetched = db.get_note(&note.id).expect("get note").expect("found");
    assert_eq!(fetched.id, note.id);
    assert_eq!(fetched.content, note.content);

    // 3. Update Note
    let updated = db
        .update_note(
            &note.id,
            UpdateNoteInput {
                title: Some("Gaia Architecture Specification".to_string()),
                content: None,
                tags: Some(vec!["rust".to_string(), "tauri".to_string(), "v2".to_string()]),
            },
        )
        .expect("update note");

    assert_eq!(updated.title, "Gaia Architecture Specification");
    assert_eq!(updated.tags, vec!["rust", "tauri", "v2"]);

    // 4. Search Notes
    let search_results = db.search_notes("copper console", false).expect("search notes");
    assert_eq!(search_results.len(), 1);
    assert_eq!(search_results[0].id, note.id);

    // 5. Archive Note (Soft archive, reversible)
    let archived = db.archive_note(&note.id).expect("archive note");
    assert!(archived.archived);

    // When listing unarchived notes, it should not appear
    let active_notes = db.list_notes(false).expect("list active notes");
    assert_eq!(active_notes.len(), 0);

    // When listing all including archived, it should appear
    let all_notes = db.list_notes(true).expect("list all notes");
    assert_eq!(all_notes.len(), 1);
    assert!(all_notes[0].archived);

    // Search without include_archived should not find it
    let search_active = db.search_notes("copper console", false).expect("search active");
    assert_eq!(search_active.len(), 0);

    // Search with include_archived should find it
    let search_all = db.search_notes("copper console", true).expect("search all");
    assert_eq!(search_all.len(), 1);

    // 6. Unarchive Note
    let restored = db.unarchive_note(&note.id).expect("unarchive note");
    assert!(!restored.archived);
    let active_after_restore = db.list_notes(false).expect("list active after restore");
    assert_eq!(active_after_restore.len(), 1);

    // 7. Audit log check - Ensure no raw note content in audit details
    let audit_entries = audit_logger.query(&Default::default()).expect("query audit");
    assert!(!audit_entries.is_empty());
    for entry in &audit_entries {
        assert_ne!(entry.details.get("title"), Some("Gaia Architecture Specification"));
        assert_ne!(entry.details.get("content"), Some("Offline-first copper console architecture with SQLite storage."));
    }
}

#[test]
fn test_contacts_crud_search_and_reversible_archive() {
    let audit_logger = AuditLogger::in_memory().expect("in-memory audit logger");
    let db = ProductivityDb::in_memory()
        .expect("in-memory db")
        .with_audit_logger(audit_logger.clone());

    // 1. Create Contact
    let contact = db
        .create_contact(CreateContactInput {
            name: "Ada Lovelace".to_string(),
            email: Some("ada@analytical.engine".to_string()),
            phone: Some("+44 1234 5678".to_string()),
            company: Some("Babbage Industries".to_string()),
            notes: Some("Pioneer in computing algorithms.".to_string()),
            tags: Some(vec!["computing".to_string(), "pioneer".to_string()]),
        })
        .expect("create contact");

    assert_eq!(contact.name, "Ada Lovelace");
    assert_eq!(contact.email.as_deref(), Some("ada@analytical.engine"));
    assert!(!contact.archived);

    // 2. Read Contact
    let fetched = db.get_contact(&contact.id).expect("get contact").expect("found");
    assert_eq!(fetched.id, contact.id);

    // 3. Update Contact
    let updated = db
        .update_contact(
            &contact.id,
            UpdateContactInput {
                name: Some("Augusta Ada King".to_string()),
                email: None,
                phone: None,
                company: Some("Analytical Mechanics".to_string()),
                notes: None,
                tags: None,
            },
        )
        .expect("update contact");

    assert_eq!(updated.name, "Augusta Ada King");
    assert_eq!(updated.company.as_deref(), Some("Analytical Mechanics"));

    // 4. Search Contacts
    let search_results = db.search_contacts("Analytical", false).expect("search contacts");
    assert_eq!(search_results.len(), 1);
    assert_eq!(search_results[0].id, contact.id);

    // 5. Reversible Archive
    let archived = db.archive_contact(&contact.id).expect("archive contact");
    assert!(archived.archived);

    let active_contacts = db.list_contacts(false).expect("list active");
    assert_eq!(active_contacts.len(), 0);

    let restored = db.unarchive_contact(&contact.id).expect("unarchive contact");
    assert!(!restored.archived);
    assert_eq!(db.list_contacts(false).expect("list").len(), 1);
}

#[test]
fn test_events_crud_search_and_reversible_archive() {
    let audit_logger = AuditLogger::in_memory().expect("in-memory audit logger");
    let db = ProductivityDb::in_memory()
        .expect("in-memory db")
        .with_audit_logger(audit_logger.clone());

    // 1. Create Event
    let event = db
        .create_event(CreateEventInput {
            title: "Gaia OS Core Sync".to_string(),
            description: Some("Weekly engineering synchronization.".to_string()),
            location: Some("Local Station Room 4".to_string()),
            start_time: "2026-08-21T15:00:00Z".to_string(),
            end_time: Some("2026-08-21T16:00:00Z".to_string()),
            all_day: Some(false),
            tags: Some(vec!["sync".to_string(), "core".to_string()]),
        })
        .expect("create event");

    assert_eq!(event.title, "Gaia OS Core Sync");
    assert_eq!(event.start_time, "2026-08-21T15:00:00Z");
    assert!(!event.archived);

    // 2. Read Event
    let fetched = db.get_event(&event.id).expect("get event").expect("found");
    assert_eq!(fetched.id, event.id);

    // 3. Update Event
    let updated = db
        .update_event(
            &event.id,
            UpdateEventInput {
                title: Some("Gaia OS Architecture Sync".to_string()),
                description: None,
                location: Some("Control Console Deck".to_string()),
                start_time: None,
                end_time: None,
                all_day: None,
                tags: None,
            },
        )
        .expect("update event");

    assert_eq!(updated.title, "Gaia OS Architecture Sync");
    assert_eq!(updated.location.as_deref(), Some("Control Console Deck"));

    // 4. Search Events
    let search_results = db.search_events("Architecture", false).expect("search events");
    assert_eq!(search_results.len(), 1);
    assert_eq!(search_results[0].id, event.id);

    // 5. Reversible Archive
    let archived = db.archive_event(&event.id).expect("archive event");
    assert!(archived.archived);

    let active_events = db.list_events(false).expect("list active");
    assert_eq!(active_events.len(), 0);

    let restored = db.unarchive_event(&event.id).expect("unarchive event");
    assert!(!restored.archived);
    assert_eq!(db.list_events(false).expect("list active").len(), 1);
}
