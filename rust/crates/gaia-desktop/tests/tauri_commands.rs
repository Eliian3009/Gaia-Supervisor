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
    assert_eq!(logs_after_draft[0].action, gaia_audit::AuditAction::DraftConfirmation);
    assert_eq!(logs_after_draft[0].outcome, gaia_audit::AuditOutcome::Pending);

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
    assert_eq!(logs_after_confirm[0].action, gaia_audit::AuditAction::ConfirmSend);
    assert_eq!(logs_after_confirm[0].outcome, gaia_audit::AuditOutcome::Allowed);

    // 5. Replay attack - try to confirm again
    let replay = state
        .confirmation_authority
        .confirm_token(&draft.token, "conv-tau-1", "openrouter", &digest);
    assert!(replay.is_err());

    // 6. Query audit logs - should record replay rejection
    let logs_after_replay = state
        .audit_logger
        .query(&Default::default())
        .expect("query logs");
    assert_eq!(logs_after_replay.len(), 3);
    assert_eq!(logs_after_replay[0].action, gaia_audit::AuditAction::TokenReplayRejected);
    assert_eq!(logs_after_replay[0].outcome, gaia_audit::AuditOutcome::Denied);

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
    creds.set_credential("openrouter_api_key", "secret-test-token").unwrap();
    assert!(creds.has_credential("openrouter_api_key").unwrap());
}

