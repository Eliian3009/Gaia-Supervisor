use gaia_audit::{
    AuditAction, AuditEntry, AuditFilter, AuditLogger, AuditOutcome, RedactedDetails,
};
use gaia_core::compute_message_digest;

#[tokio::test]
async fn test_audit_log_persists_to_sqlite_in_memory() {
    let logger = AuditLogger::in_memory().expect("in-memory db");

    let digest = compute_message_digest("Sensitive prompt text 1234");
    let entry = AuditEntry {
        id: "evt-1".to_string(),
        timestamp: "2026-08-20T23:30:00Z".to_string(),
        conversation_id: Some("conv-1".to_string()),
        provider: "openrouter".to_string(),
        action: AuditAction::ConfirmSend,
        outcome: AuditOutcome::Allowed,
        message_digest: Some(digest.clone()),
        details: RedactedDetails::new()
            .with_field("model", "qwen/qwen-2.5-72b-instruct")
            .with_field("prompt_len", "28"),
    };

    logger.record(&entry).expect("record audit");

    let records = logger.query(&AuditFilter::default()).expect("query audit");
    assert_eq!(records.len(), 1);
    assert_eq!(records[0].id, "evt-1");
    assert_eq!(records[0].action, AuditAction::ConfirmSend);
    assert_eq!(records[0].outcome, AuditOutcome::Allowed);
    assert_eq!(records[0].message_digest.as_deref(), Some(digest.as_str()));
}

#[tokio::test]
async fn test_audit_log_redaction_keeps_secrets_and_raw_prompts_out() {
    let logger = AuditLogger::in_memory().expect("in-memory db");
    let raw_secret = "sk-or-v1-super-secret-api-key-that-must-never-leak";
    let raw_prompt = "Hello my private password is secret123";
    let digest = compute_message_digest(raw_prompt);

    // Try to record an audit entry with sanitized details
    let mut details = RedactedDetails::new();
    details.insert_safe("key_id", "openrouter_default");
    details.insert_safe("prompt_char_count", raw_prompt.len().to_string());
    // Notice we do NOT store raw_secret or raw_prompt in details

    let entry = AuditEntry {
        id: "evt-2".to_string(),
        timestamp: "2026-08-20T23:31:00Z".to_string(),
        conversation_id: Some("conv-2".to_string()),
        provider: "openrouter".to_string(),
        action: AuditAction::TokenDenied,
        outcome: AuditOutcome::Denied,
        message_digest: Some(digest),
        details,
    };

    logger.record(&entry).expect("record audit");

    // Retrieve and verify raw strings do NOT appear in the database or serialization
    let records = logger.query(&AuditFilter::default()).expect("query audit");
    let serialized = serde_json::to_string(&records).expect("serialize");

    assert!(
        !serialized.contains(raw_secret),
        "Audit must not contain secrets"
    );
    assert!(
        !serialized.contains("secret123"),
        "Audit must not contain raw prompt tokens"
    );
    assert!(
        !serialized.contains("Hello my private password"),
        "Audit must not contain raw prompt"
    );
}

#[tokio::test]
async fn test_audit_query_filter_by_conversation_and_outcome() {
    let logger = AuditLogger::in_memory().expect("in-memory db");

    for i in 1..=5 {
        let entry = AuditEntry {
            id: format!("evt-{i}"),
            timestamp: format!("2026-08-20T23:3{i}:00Z"),
            conversation_id: Some(if i % 2 == 0 {
                "conv-even".to_string()
            } else {
                "conv-odd".to_string()
            }),
            provider: if i <= 3 {
                "openrouter".to_string()
            } else {
                "compatible_cloud".to_string()
            },
            action: AuditAction::ConfirmSend,
            outcome: if i == 3 {
                AuditOutcome::Denied
            } else {
                AuditOutcome::Allowed
            },
            message_digest: Some(compute_message_digest(&format!("msg-{i}"))),
            details: RedactedDetails::new(),
        };
        logger.record(&entry).expect("record");
    }

    // Filter by conversation
    let filter_conv = AuditFilter {
        conversation_id: Some("conv-even".to_string()),
        ..Default::default()
    };
    let results_conv = logger.query(&filter_conv).expect("query");
    assert_eq!(results_conv.len(), 2); // 2 and 4

    // Filter by outcome Denied
    let filter_denied = AuditFilter {
        outcome: Some(AuditOutcome::Denied),
        ..Default::default()
    };
    let results_denied = logger.query(&filter_denied).expect("query");
    assert_eq!(results_denied.len(), 1);
    assert_eq!(results_denied[0].id, "evt-3");
}
