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
                tags: Some(vec![
                    "rust".to_string(),
                    "tauri".to_string(),
                    "v2".to_string(),
                ]),
            },
        )
        .expect("update note");

    assert_eq!(updated.title, "Gaia Architecture Specification");
    assert_eq!(updated.tags, vec!["rust", "tauri", "v2"]);

    // 4. Search Notes
    let search_results = db
        .search_notes("copper console", false)
        .expect("search notes");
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
    let search_active = db
        .search_notes("copper console", false)
        .expect("search active");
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
    let audit_entries = audit_logger
        .query(&Default::default())
        .expect("query audit");
    assert!(!audit_entries.is_empty());
    for entry in &audit_entries {
        assert_ne!(
            entry.details.get("title"),
            Some("Gaia Architecture Specification")
        );
        assert_ne!(
            entry.details.get("content"),
            Some("Offline-first copper console architecture with SQLite storage.")
        );
    }
}

#[test]
fn test_search_audit_does_not_leak_raw_query_text() {
    let audit_logger = AuditLogger::in_memory().expect("in-memory audit logger");
    let db = ProductivityDb::in_memory()
        .expect("in-memory db")
        .with_audit_logger(audit_logger.clone());

    let raw_secret_note_query = "super_confidential_note_search_term_12345";
    let raw_secret_contact_query = "super_confidential_contact_search_term_67890";
    let raw_secret_event_query = "super_confidential_event_search_term_abcdef";

    let _ = db.search_notes(raw_secret_note_query, false);
    let _ = db.search_contacts(raw_secret_contact_query, false);
    let _ = db.search_events(raw_secret_event_query, false);

    let audit_entries = audit_logger
        .query(&Default::default())
        .expect("query audit");
    assert_eq!(audit_entries.len(), 3);

    for entry in &audit_entries {
        // Assert that raw queries are NOT in entity_id or details
        assert_ne!(entry.details.get("entity_id"), Some(raw_secret_note_query));
        assert_ne!(
            entry.details.get("entity_id"),
            Some(raw_secret_contact_query)
        );
        assert_ne!(entry.details.get("entity_id"), Some(raw_secret_event_query));

        if let Some(entity_id) = entry.details.get("entity_id") {
            assert!(!entity_id.contains(raw_secret_note_query));
            assert!(!entity_id.contains(raw_secret_contact_query));
            assert!(!entity_id.contains(raw_secret_event_query));
            assert!(entity_id.starts_with("digest:"));
        }
    }
}

#[test]
fn test_update_event_rejects_empty_or_whitespace_start_time() {
    let db = ProductivityDb::in_memory().expect("in-memory db");

    let event = db
        .create_event(CreateEventInput {
            title: "Launch Review".to_string(),
            description: None,
            location: None,
            start_time: "2026-08-21T18:00:00Z".to_string(),
            end_time: None,
            all_day: None,
            tags: None,
        })
        .expect("create event");

    // Empty start_time in update_event must be rejected
    let res_empty = db.update_event(
        &event.id,
        UpdateEventInput {
            start_time: Some("".to_string()),
            ..Default::default()
        },
    );
    assert!(res_empty.is_err(), "empty start_time must fail validation");

    // Whitespace start_time in update_event must be rejected
    let res_whitespace = db.update_event(
        &event.id,
        UpdateEventInput {
            start_time: Some("   \t\n  ".to_string()),
            ..Default::default()
        },
    );
    assert!(
        res_whitespace.is_err(),
        "whitespace start_time must fail validation"
    );
}

#[test]
fn test_search_escapes_wildcards_and_escape_char_literally() {
    let db = ProductivityDb::in_memory().expect("in-memory db");

    // Notes wildcard testing
    // % test
    db.create_note(CreateNoteInput {
        title: "Progress 100% complete".to_string(),
        content: "Detailed metrics for 100% completion".to_string(),
        tags: None,
    })
    .expect("create note");
    db.create_note(CreateNoteInput {
        title: "Progress 1000 items processed".to_string(),
        content: "Detailed metrics for 1000 items".to_string(),
        tags: None,
    })
    .expect("create note");

    // _ test
    db.create_note(CreateNoteInput {
        title: "Test_File_v1".to_string(),
        content: "Underscore naming test".to_string(),
        tags: None,
    })
    .expect("create note");
    db.create_note(CreateNoteInput {
        title: "TestXFileXv1".to_string(),
        content: "Non underscore naming test".to_string(),
        tags: None,
    })
    .expect("create note");

    // \ test
    db.create_note(CreateNoteInput {
        title: "Path C:\\gaia\\notes".to_string(),
        content: "Windows style path with backslash".to_string(),
        tags: None,
    })
    .expect("create note");
    db.create_note(CreateNoteInput {
        title: "Path C:gaianotes".to_string(),
        content: "Without backslash".to_string(),
        tags: None,
    })
    .expect("create note");

    // Literal search for "100%" should only match the one with literal '%'
    let percent_results = db.search_notes("100%", false).expect("search %");
    assert_eq!(
        percent_results.len(),
        1,
        "search for '100%' should only match literal '%'"
    );
    assert_eq!(percent_results[0].title, "Progress 100% complete");

    // Literal search for "Test_File" should only match literal '_'
    let underscore_results = db.search_notes("Test_File", false).expect("search _");
    assert_eq!(
        underscore_results.len(),
        1,
        "search for 'Test_File' should only match literal '_'"
    );
    assert_eq!(underscore_results[0].title, "Test_File_v1");

    // Literal search for "C:\gaia" should only match literal '\'
    let backslash_results = db.search_notes("C:\\gaia", false).expect("search \\");
    assert_eq!(
        backslash_results.len(),
        1,
        "search for 'C:\\gaia' should match literal backslash"
    );
    assert_eq!(backslash_results[0].title, "Path C:\\gaia\\notes");

    // Contacts wildcard testing
    db.create_contact(CreateContactInput {
        name: "User_One".to_string(),
        email: Some("user_one@example.com".to_string()),
        phone: None,
        company: Some("100% Secure Ltd".to_string()),
        notes: None,
        tags: None,
    })
    .expect("create contact");
    db.create_contact(CreateContactInput {
        name: "UserXOne".to_string(),
        email: Some("userXone@example.com".to_string()),
        phone: None,
        company: Some("1000 Secure Ltd".to_string()),
        notes: None,
        tags: None,
    })
    .expect("create contact");

    let contact_percent = db.search_contacts("100%", false).expect("search contact %");
    assert_eq!(contact_percent.len(), 1);
    assert_eq!(contact_percent[0].name, "User_One");

    let contact_underscore = db
        .search_contacts("User_One", false)
        .expect("search contact _");
    assert_eq!(contact_underscore.len(), 1);
    assert_eq!(contact_underscore[0].name, "User_One");

    // Events wildcard testing
    db.create_event(CreateEventInput {
        title: "Sprint_Planning_v1".to_string(),
        description: Some("Discussion on 50% target".to_string()),
        location: None,
        start_time: "2026-08-22T10:00:00Z".to_string(),
        end_time: None,
        all_day: None,
        tags: None,
    })
    .expect("create event");
    db.create_event(CreateEventInput {
        title: "SprintXPlanningXv1".to_string(),
        description: Some("Discussion on 500 target".to_string()),
        location: None,
        start_time: "2026-08-22T11:00:00Z".to_string(),
        end_time: None,
        all_day: None,
        tags: None,
    })
    .expect("create event");

    let event_underscore = db
        .search_events("Sprint_Planning", false)
        .expect("search event _");
    assert_eq!(event_underscore.len(), 1);
    assert_eq!(event_underscore[0].title, "Sprint_Planning_v1");

    let event_percent = db.search_events("50%", false).expect("search event %");
    assert_eq!(event_percent.len(), 1);
    assert_eq!(event_percent[0].title, "Sprint_Planning_v1");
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
    let fetched = db
        .get_contact(&contact.id)
        .expect("get contact")
        .expect("found");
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
    let search_results = db
        .search_contacts("Analytical", false)
        .expect("search contacts");
    assert_eq!(search_results.len(), 1);
    assert_eq!(search_results[0].id, contact.id);

    // 5. Reversible Archive
    let archived = db.archive_contact(&contact.id).expect("archive contact");
    assert!(archived.archived);

    let active_contacts = db.list_contacts(false).expect("list active");
    assert_eq!(active_contacts.len(), 0);

    let restored = db
        .unarchive_contact(&contact.id)
        .expect("unarchive contact");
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
    let search_results = db
        .search_events("Architecture", false)
        .expect("search events");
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
