use gaia_core::compute_message_digest;
use gaia_trust::{ConfirmationAuthority, ConfirmationDraftRequest, TrustError};
use std::time::Duration;

#[tokio::test]
async fn test_draft_confirmation_token_binds_provider_conversation_and_digest() {
    let authority = ConfirmationAuthority::new(Duration::from_secs(60));
    let raw_prompt = "Hello cloud model, what is the weather?";
    let digest = compute_message_digest(raw_prompt);

    let draft_req = ConfirmationDraftRequest {
        conversation_id: "conv-123".to_string(),
        provider: "openrouter".to_string(),
        message_digest: digest.clone(),
        description: "Send prompt to OpenRouter".to_string(),
    };

    let draft = authority
        .issue_draft(draft_req)
        .expect("should issue draft");
    assert!(!draft.token.is_empty());
    assert_eq!(draft.conversation_id, "conv-123");
    assert_eq!(draft.provider, "openrouter");
    assert_eq!(draft.message_digest, digest);

    // Valid confirmation succeeds
    let confirmed = authority.confirm_token(&draft.token, "conv-123", "openrouter", &digest);
    assert!(
        confirmed.is_ok(),
        "Confirmation with exact match should succeed"
    );
}

#[tokio::test]
async fn test_rejects_provider_mismatch() {
    let authority = ConfirmationAuthority::new(Duration::from_secs(60));
    let digest = compute_message_digest("test message");

    let draft = authority
        .issue_draft(ConfirmationDraftRequest {
            conversation_id: "conv-123".to_string(),
            provider: "openrouter".to_string(),
            message_digest: digest.clone(),
            description: "Send to OpenRouter".to_string(),
        })
        .expect("draft issue");

    let result = authority.confirm_token(
        &draft.token,
        "conv-123",
        "compatible_cloud", // mismatched provider!
        &digest,
    );

    assert!(matches!(result, Err(TrustError::ProviderMismatch { .. })));
}

#[tokio::test]
async fn test_rejects_conversation_mismatch() {
    let authority = ConfirmationAuthority::new(Duration::from_secs(60));
    let digest = compute_message_digest("test message");

    let draft = authority
        .issue_draft(ConfirmationDraftRequest {
            conversation_id: "conv-123".to_string(),
            provider: "openrouter".to_string(),
            message_digest: digest.clone(),
            description: "Send to OpenRouter".to_string(),
        })
        .expect("draft issue");

    let result = authority.confirm_token(
        &draft.token,
        "conv-999", // mismatched conversation!
        "openrouter",
        &digest,
    );

    assert!(matches!(
        result,
        Err(TrustError::ConversationMismatch { .. })
    ));
}

#[tokio::test]
async fn test_rejects_message_digest_tampering() {
    let authority = ConfirmationAuthority::new(Duration::from_secs(60));
    let original_digest = compute_message_digest("original prompt");
    let tampered_digest = compute_message_digest("tampered prompt with exfiltration");

    let draft = authority
        .issue_draft(ConfirmationDraftRequest {
            conversation_id: "conv-123".to_string(),
            provider: "openrouter".to_string(),
            message_digest: original_digest,
            description: "Send to OpenRouter".to_string(),
        })
        .expect("draft issue");

    let result = authority.confirm_token(
        &draft.token,
        "conv-123",
        "openrouter",
        &tampered_digest, // tampered digest!
    );

    assert!(matches!(result, Err(TrustError::DigestMismatch { .. })));
}

#[tokio::test]
async fn test_single_use_token_rejection() {
    let authority = ConfirmationAuthority::new(Duration::from_secs(60));
    let digest = compute_message_digest("prompt");

    let draft = authority
        .issue_draft(ConfirmationDraftRequest {
            conversation_id: "conv-123".to_string(),
            provider: "openrouter".to_string(),
            message_digest: digest.clone(),
            description: "Send to OpenRouter".to_string(),
        })
        .expect("draft issue");

    // First use: success
    let first = authority.confirm_token(&draft.token, "conv-123", "openrouter", &digest);
    assert!(first.is_ok());

    // Second use: REJECTED (already consumed / not found)
    let second = authority.confirm_token(&draft.token, "conv-123", "openrouter", &digest);
    assert!(matches!(second, Err(TrustError::TokenNotFoundOrConsumed)));
}

#[tokio::test]
async fn test_token_expiry() {
    // 50ms TTL for quick test
    let authority = ConfirmationAuthority::new(Duration::from_millis(50));
    let digest = compute_message_digest("prompt");

    let draft = authority
        .issue_draft(ConfirmationDraftRequest {
            conversation_id: "conv-123".to_string(),
            provider: "openrouter".to_string(),
            message_digest: digest.clone(),
            description: "Send to OpenRouter".to_string(),
        })
        .expect("draft issue");

    // Sleep past TTL
    tokio::time::sleep(Duration::from_millis(80)).await;

    let result = authority.confirm_token(&draft.token, "conv-123", "openrouter", &digest);
    assert!(matches!(result, Err(TrustError::TokenExpired)));
}

#[tokio::test]
async fn test_local_provider_does_not_need_token() {
    let authority = ConfirmationAuthority::new(Duration::from_secs(60));
    assert!(!authority.requires_confirmation("ollama"));
    assert!(authority.requires_confirmation("openrouter"));
    assert!(authority.requires_confirmation("compatible_cloud"));
}
