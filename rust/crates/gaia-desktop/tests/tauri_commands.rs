use gaia_core::compute_message_digest;
use gaia_trust::ConfirmationDraftRequest;

#[tokio::test]
async fn test_desktop_confirmation_and_audit_flow() {
    let state = gaia_desktop::AppState::default();
    let prompt = "Classified system telemetry request";
    let digest = compute_message_digest(prompt);

    // 1. Issue confirmation draft
    let draft_req = ConfirmationDraftRequest {
        conversation_id: "conv-tau-1".to_string(),
        provider: "openrouter".to_string(),
        message_digest: digest.clone(),
        description: "Request external OpenRouter completion".to_string(),
    };
    let draft = state
        .confirmation_authority
        .issue_draft(draft_req)
        .expect("draft issued");

    // 2. Query audit logs - should see pending draft confirmation
    let logs_after_draft = state
        .audit_logger
        .query(&Default::default())
        .expect("query logs");
    assert_eq!(logs_after_draft.len(), 1);
    assert_eq!(
        logs_after_draft[0].action,
        gaia_audit::AuditAction::DraftConfirmation
    );
    assert_eq!(
        logs_after_draft[0].outcome,
        gaia_audit::AuditOutcome::Pending
    );

    // 3. Confirm token
    let confirmed = state
        .confirmation_authority
        .confirm_token(&draft.token, "conv-tau-1", "openrouter", &digest)
        .expect("confirm token");
    assert_eq!(confirmed.token, draft.token);

    // 4. Query audit logs - should see confirm send allowed
    let logs_after_confirm = state
        .audit_logger
        .query(&Default::default())
        .expect("query logs");
    assert_eq!(logs_after_confirm.len(), 2);
    // Most recent first
    assert_eq!(
        logs_after_confirm[0].action,
        gaia_audit::AuditAction::ConfirmSend
    );
    assert_eq!(
        logs_after_confirm[0].outcome,
        gaia_audit::AuditOutcome::Allowed
    );

    // 5. Replay attack - try to confirm again
    let replay = state.confirmation_authority.confirm_token(
        &draft.token,
        "conv-tau-1",
        "openrouter",
        &digest,
    );
    assert!(replay.is_err());

    // 6. Query audit logs - should record replay rejection
    let logs_after_replay = state
        .audit_logger
        .query(&Default::default())
        .expect("query logs");
    assert_eq!(logs_after_replay.len(), 3);
    assert_eq!(
        logs_after_replay[0].action,
        gaia_audit::AuditAction::TokenReplayRejected
    );
    assert_eq!(
        logs_after_replay[0].outcome,
        gaia_audit::AuditOutcome::Denied
    );

    // 7. Chat database operations through AppState
    let conv = state
        .chat_db
        .create_conversation("Integration Station", "ollama", "qwen2.5:3b")
        .expect("create conversation");
    assert_eq!(conv.title, "Integration Station");

    let convs = state.chat_db.list_conversations().expect("list");
    assert_eq!(convs.len(), 1);

    // 8. Provider status check
    let creds = state.credential_store.clone();
    assert!(!creds.has_credential("openrouter_api_key").unwrap());
    creds
        .set_credential("openrouter_api_key", "secret-test-token")
        .unwrap();
    assert!(creds.has_credential("openrouter_api_key").unwrap());

    // 9. Productivity DB operations through AppState
    let note = state
        .productivity_db
        .create_note(gaia_productivity::CreateNoteInput {
            title: "Desktop Note".to_string(),
            content: "Desktop content".to_string(),
            tags: Some(vec!["app_state".to_string()]),
        })
        .expect("create note via app state");
    assert_eq!(note.title, "Desktop Note");

    let contact = state
        .productivity_db
        .create_contact(gaia_productivity::CreateContactInput {
            name: "Desktop Contact".to_string(),
            email: Some("contact@desktop.local".to_string()),
            phone: None,
            company: None,
            notes: None,
            tags: None,
        })
        .expect("create contact via app state");
    assert_eq!(contact.name, "Desktop Contact");

    let event = state
        .productivity_db
        .create_event(gaia_productivity::CreateEventInput {
            title: "Desktop Event".to_string(),
            description: None,
            location: None,
            start_time: "2026-08-21T18:00:00Z".to_string(),
            end_time: None,
            all_day: Some(true),
            tags: None,
        })
        .expect("create event via app state");
    assert_eq!(event.title, "Desktop Event");
    assert!(event.all_day);

    // Verify module registry exposes notes, contacts, agenda
    let registry = state.module_registry.lock().unwrap();
    assert!(registry.is_enabled("notes"));
    assert!(registry.is_enabled("contacts"));
    assert!(registry.is_enabled("agenda"));

    // 10. Knowledge DB operations through AppState
    let temp = tempfile::tempdir().expect("tempdir");
    let workspace_dir = temp.path().join("ws");
    std::fs::create_dir_all(&workspace_dir).expect("mkdir");
    std::fs::write(workspace_dir.join("doc.txt"), "Desktop knowledge indexing").expect("write");

    let workspace = state
        .knowledge_db
        .register_workspace(
            workspace_dir.to_str().expect("path"),
            Some("Desktop WS".to_string()),
        )
        .expect("register workspace");
    assert_eq!(workspace.label.as_deref(), Some("Desktop WS"));

    let indexed = state
        .knowledge_db
        .index_workspace_file(&workspace.id, "doc.txt")
        .expect("index file");
    assert!(indexed.content.contains("Desktop knowledge"));

    let telemetry = state.get_local_telemetry();
    assert!(telemetry.cpu_usage_percent >= 0.0 && telemetry.cpu_usage_percent <= 100.0);
    assert!(telemetry.total_memory_mb > 0);
    assert_eq!(telemetry.source, "rust-sysinfo");

    // 11. System Service operations through AppState
    let sys_telemetry = state
        .system_service
        .get_telemetry()
        .expect("system telemetry");
    assert_eq!(sys_telemetry.source, "rust-sysinfo");
    assert!(sys_telemetry.total_memory_mb > 0);

    let sys_snapshot = state
        .system_service
        .get_snapshot()
        .expect("system snapshot");
    assert_eq!(sys_snapshot.source, "rust-sysinfo");
    assert!(!sys_snapshot.is_simulated);
    assert!(!sys_snapshot.collected_at.is_empty());

    let health_diagnostic = state
        .system_service
        .run_diagnostic()
        .expect("run diagnostic");
    assert_eq!(health_diagnostic.source, "rust-sysinfo");
    assert!(!health_diagnostic.evaluated_at.is_empty());
    for guidance in &health_diagnostic.remediation_guidance {
        assert!(guidance.is_safe_read_only);
    }

    // Verify module registry exposes system and sante
    assert!(registry.is_enabled("system"));
    assert!(registry.is_enabled("sante"));

    // 12. Network Service operations through AppState
    let net_telemetry = state
        .network_service
        .get_telemetry()
        .expect("network telemetry");
    assert_eq!(net_telemetry.source, "rust-sysinfo-network");
    assert!(!net_telemetry.is_simulated);

    let net_snapshot = state
        .network_service
        .get_snapshot()
        .expect("network snapshot");
    assert_eq!(net_snapshot.source, "rust-sysinfo-network");
    assert!(!net_snapshot.is_simulated);
    assert!(!net_snapshot.collected_at.is_empty());

    let net_diagnostic = state
        .network_service
        .run_diagnostic()
        .expect("network diagnostic");
    assert_eq!(net_diagnostic.source, "rust-sysinfo-network");
    assert!(!net_diagnostic.evaluated_at.is_empty());
    for guidance in &net_diagnostic.remediation_guidance {
        assert!(guidance.is_safe_read_only);
    }

    // Verify module registry exposes reseau and connexion
    assert!(registry.is_enabled("reseau"));
    assert!(registry.is_enabled("connexion"));
}

#[test]
fn persistent_app_state_survives_reopening() {
    let temp = tempfile::tempdir().expect("temporary app data directory");
    let workspace_dir = temp.path().join("workspace");
    std::fs::create_dir_all(&workspace_dir).expect("workspace directory");
    std::fs::write(workspace_dir.join("knowledge.txt"), "persistent knowledge")
        .expect("knowledge file");

    let conversation_id;
    let workspace_id;
    {
        let state = gaia_desktop::AppState::open(temp.path()).expect("open persistent state");
        let conversation = state
            .chat_db
            .create_conversation("Persistent", "ollama", "qwen2.5:3b")
            .expect("create conversation");
        conversation_id = conversation.id;
        let workspace = state
            .knowledge_db
            .register_workspace(workspace_dir.to_str().unwrap(), None)
            .expect("register workspace");
        workspace_id = workspace.id;
    }

    let reopened = gaia_desktop::AppState::open(temp.path()).expect("reopen persistent state");
    assert!(reopened
        .chat_db
        .get_conversation(&conversation_id)
        .expect("read conversation")
        .is_some());
    assert!(reopened
        .knowledge_db
        .get_workspace(&workspace_id)
        .expect("read workspace")
        .is_some());
}
