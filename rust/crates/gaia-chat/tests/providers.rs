use gaia_audit::AuditLogger;
use gaia_chat::adapters::cloud::CompatibleCloudAdapter;
use gaia_chat::adapters::ollama::OllamaAdapter;
use gaia_chat::adapters::openrouter::OpenRouterAdapter;
use gaia_chat::credentials::{CredentialStore, InMemoryCredentialStore};
use gaia_chat::db::ChatDb;
use gaia_chat::orchestrator::{ChatOrchestrator, ChatStreamEvent};
use gaia_chat::provider::ChatProvider;
use gaia_chat::types::{ChatMessage, ChatRequest, MessageRole};
use gaia_chat::ChatError;
use gaia_core::compute_message_digest;
use gaia_core::providers::ProviderKind;
use gaia_trust::{ConfirmationAuthority, ConfirmationDraftRequest};
use std::sync::{Arc, Mutex};
use std::time::Duration;
use tokio_util::sync::CancellationToken;
use wiremock::matchers::{header, method, path};
use wiremock::{Mock, MockServer, ResponseTemplate};

#[tokio::test]
async fn test_local_ollama_streaming_success_without_token() {
    let mock_server = MockServer::start().await;

    // Ollama streaming NDJSON response format
    let ndjson_body = "{\"message\":{\"role\":\"assistant\",\"content\":\"Hello \"},\"done\":false}\n{\"message\":{\"role\":\"assistant\",\"content\":\"from Ollama!\"},\"done\":true}\n";

    Mock::given(method("POST"))
        .and(path("/api/chat"))
        .respond_with(ResponseTemplate::new(200).set_body_raw(ndjson_body, "application/x-ndjson"))
        .expect(1)
        .mount(&mock_server)
        .await;

    let adapter = OllamaAdapter::new(mock_server.uri(), "qwen2.5:3b".to_string());
    assert_eq!(adapter.kind(), ProviderKind::Ollama);
    assert!(adapter.is_enabled());
    assert!(!adapter.requires_confirmation());

    let req = ChatRequest {
        conversation_id: "conv-ollama-1".to_string(),
        messages: vec![ChatMessage::user("conv-ollama-1", "Hi there!")],
        model: "qwen2.5:3b".to_string(),
        confirmation_token: None,
        temperature: None,
        max_tokens: None,
    };

    let cancel_token = CancellationToken::new();
    let events = Arc::new(Mutex::new(Vec::new()));
    let events_clone = events.clone();

    let result = adapter
        .stream_chat(req, cancel_token, move |event| {
            events_clone.lock().unwrap().push(event);
        })
        .await;

    assert!(
        result.is_ok(),
        "Local Ollama streaming should succeed without token"
    );
    let full_content = result.unwrap();
    assert_eq!(full_content, "Hello from Ollama!");

    let recorded = events.lock().unwrap().clone();
    assert!(recorded
        .iter()
        .any(|e| matches!(e, ChatStreamEvent::Delta { delta, .. } if delta == "Hello ")));
    assert!(recorded
        .iter()
        .any(|e| matches!(e, ChatStreamEvent::Delta { delta, .. } if delta == "from Ollama!")));
    assert!(recorded
        .iter()
        .any(|e| matches!(e, ChatStreamEvent::Done { .. })));
}

#[tokio::test]
async fn test_openrouter_disabled_by_default_and_requires_confirmation() {
    let creds = Arc::new(InMemoryCredentialStore::new());
    let _authority = ConfirmationAuthority::new(Duration::from_secs(60));

    let adapter = OpenRouterAdapter::new(
        "https://openrouter.ai/api/v1".to_string(),
        "anthropic/claude-3".to_string(),
        creds.clone(),
    );
    assert_eq!(adapter.kind(), ProviderKind::Openrouter);
    assert!(
        !adapter.is_enabled(),
        "OpenRouter should be disabled by default"
    );
    assert!(adapter.requires_confirmation());

    // 1. Attempt to stream while disabled
    let req = ChatRequest {
        conversation_id: "conv-openrouter-1".to_string(),
        messages: vec![ChatMessage::user("conv-openrouter-1", "Hello OpenRouter")],
        model: "anthropic/claude-3".to_string(),
        confirmation_token: None,
        temperature: None,
        max_tokens: None,
    };

    let cancel_token = CancellationToken::new();
    let res = adapter
        .stream_chat(req.clone(), cancel_token.clone(), |_| {})
        .await;
    assert!(
        matches!(res, Err(ChatError::ProviderDisabled(_))),
        "Disabled provider must fail closed"
    );

    // 2. Enable provider but missing confirmation token
    let mut enabled_adapter = adapter.clone();
    enabled_adapter.set_enabled(true);
    creds
        .set_credential("openrouter_api_key", "sk-or-v1-fake-secret-key-12345")
        .unwrap();

    let res_no_token = enabled_adapter
        .stream_chat(req.clone(), cancel_token.clone(), |_| {})
        .await;
    assert!(
        matches!(res_no_token, Err(ChatError::ConfirmationRequired(_))),
        "External provider without token must fail closed"
    );
}

#[tokio::test]
async fn test_confirmed_openrouter_send_with_mock_http_server() {
    let mock_server = MockServer::start().await;

    let sse_body = "data: {\"choices\":[{\"delta\":{\"content\":\"OpenRouter \"}}]}\n\ndata: {\"choices\":[{\"delta\":{\"content\":\"streaming \"}}]}\n\ndata: {\"choices\":[{\"delta\":{\"content\":\"response.\"}}]}\n\ndata: [DONE]\n\n";

    Mock::given(method("POST"))
        .and(path("/chat/completions"))
        .and(header(
            "Authorization",
            "Bearer sk-or-v1-fake-secret-key-12345",
        ))
        .respond_with(ResponseTemplate::new(200).set_body_raw(sse_body, "text/event-stream"))
        .expect(1)
        .mount(&mock_server)
        .await;

    let creds = Arc::new(InMemoryCredentialStore::new());
    creds
        .set_credential("openrouter_api_key", "sk-or-v1-fake-secret-key-12345")
        .unwrap();

    let audit = AuditLogger::in_memory().unwrap();
    let authority =
        ConfirmationAuthority::new(Duration::from_secs(60)).with_audit_logger(audit.clone());

    let mut adapter = OpenRouterAdapter::new(
        mock_server.uri(),
        "mistral/mistral-large".to_string(),
        creds,
    );
    adapter.set_enabled(true);

    let prompt = "Classified analysis prompt";
    let digest = compute_message_digest(prompt);

    // Issue Trust=0 confirmation token
    let draft = authority
        .issue_draft(ConfirmationDraftRequest {
            conversation_id: "conv-or-2".to_string(),
            provider: "openrouter".to_string(),
            message_digest: digest.clone(),
            description: "Send prompt to OpenRouter".to_string(),
        })
        .expect("issue draft");

    // Consume and verify token with adapter
    let req = ChatRequest {
        conversation_id: "conv-or-2".to_string(),
        messages: vec![ChatMessage::user("conv-or-2", prompt)],
        model: "mistral/mistral-large".to_string(),
        confirmation_token: Some(draft.token.clone()),
        temperature: None,
        max_tokens: None,
    };

    let cancel_token = CancellationToken::new();
    let events = Arc::new(Mutex::new(Vec::new()));
    let events_clone = events.clone();

    // Adapter checks confirmation with authority
    let response = adapter
        .stream_chat_with_trust(req, cancel_token, &authority, move |ev| {
            events_clone.lock().unwrap().push(ev);
        })
        .await
        .expect("Streaming should succeed with valid confirmed token");

    assert_eq!(response, "OpenRouter streaming response.");

    // Verify token replay fails closed and sends NO http request
    let replay_req = ChatRequest {
        conversation_id: "conv-or-2".to_string(),
        messages: vec![ChatMessage::user("conv-or-2", prompt)],
        model: "mistral/mistral-large".to_string(),
        confirmation_token: Some(draft.token.clone()), // same consumed token
        temperature: None,
        max_tokens: None,
    };

    let replay_result = adapter
        .stream_chat_with_trust(replay_req, CancellationToken::new(), &authority, |_| {})
        .await;

    assert!(
        matches!(replay_result, Err(ChatError::ConfirmationFailed(_))),
        "Replay token must fail closed"
    );
}

#[tokio::test]
async fn test_compatible_cloud_adapter_streaming_and_redacted_errors() {
    let mock_server = MockServer::start().await;

    // 401 Unauthorized with sensitive details
    Mock::given(method("POST"))
        .and(path("/v1/chat/completions"))
        .respond_with(ResponseTemplate::new(401).set_body_json(serde_json::json!({
            "error": {
                "message": "Incorrect API key provided: sk-cloud-secret-token-9999",
                "type": "invalid_request_error"
            }
        })))
        .expect(1)
        .mount(&mock_server)
        .await;

    let creds = Arc::new(InMemoryCredentialStore::new());
    creds
        .set_credential("compatible_cloud_api_key", "sk-cloud-secret-token-9999")
        .unwrap();

    let audit = AuditLogger::in_memory().unwrap();
    let authority =
        ConfirmationAuthority::new(Duration::from_secs(60)).with_audit_logger(audit.clone());

    let mut adapter = CompatibleCloudAdapter::new(
        format!("{}/v1", mock_server.uri()),
        "gpt-4o".to_string(),
        creds,
    );
    adapter.set_enabled(true);

    let prompt = "Secret corporate forecast";
    let digest = compute_message_digest(prompt);

    let draft = authority
        .issue_draft(ConfirmationDraftRequest {
            conversation_id: "conv-cloud-1".to_string(),
            provider: "compatible_cloud".to_string(),
            message_digest: digest.clone(),
            description: "Cloud completion".to_string(),
        })
        .unwrap();

    let req = ChatRequest {
        conversation_id: "conv-cloud-1".to_string(),
        messages: vec![ChatMessage::user("conv-cloud-1", prompt)],
        model: "gpt-4o".to_string(),
        confirmation_token: Some(draft.token),
        temperature: None,
        max_tokens: None,
    };

    let res = adapter
        .stream_chat_with_trust(req, CancellationToken::new(), &authority, |_| {})
        .await;

    assert!(matches!(res, Err(ChatError::AuthFailed(_))));
    let err_msg = format!("{:?}", res.unwrap_err());
    assert!(
        !err_msg.contains("sk-cloud-secret-token-9999"),
        "Error message must redact/never leak API secrets"
    );
}

#[tokio::test]
async fn test_chat_stream_cancellation() {
    let mock_server = MockServer::start().await;

    // Server delays response
    Mock::given(method("POST"))
        .and(path("/api/chat"))
        .respond_with(
            ResponseTemplate::new(200)
                .set_delay(Duration::from_millis(500))
                .set_body_raw(
                    "{\"message\":{\"content\":\"delayed response\"},\"done\":true}\n",
                    "application/x-ndjson",
                ),
        )
        .mount(&mock_server)
        .await;

    let adapter = OllamaAdapter::new(mock_server.uri(), "llama3".to_string());
    let req = ChatRequest {
        conversation_id: "conv-cancel-1".to_string(),
        messages: vec![ChatMessage::user("conv-cancel-1", "test cancel")],
        model: "llama3".to_string(),
        confirmation_token: None,
        temperature: None,
        max_tokens: None,
    };

    let cancel_token = CancellationToken::new();
    let cancel_token_clone = cancel_token.clone();

    // Cancel after 50ms
    tokio::spawn(async move {
        tokio::time::sleep(Duration::from_millis(50)).await;
        cancel_token_clone.cancel();
    });

    let res = adapter.stream_chat(req, cancel_token, |_| {}).await;
    assert!(
        matches!(res, Err(ChatError::Cancelled)),
        "Stream must abort promptly when cancellation token is triggered"
    );
}

#[tokio::test]
async fn test_sqlite_conversation_and_message_persistence() {
    let db = ChatDb::in_memory().expect("in-memory db");

    // 1. Create conversation
    let conv = db
        .create_conversation("Project Analysis", "ollama", "qwen2.5:3b")
        .expect("create conversation");
    assert_eq!(conv.title, "Project Analysis");
    assert_eq!(conv.provider, "ollama");

    // 2. Append messages
    let user_msg = db
        .append_message(&conv.id, MessageRole::User, "What is the status of node 1?")
        .expect("append user message");
    assert_eq!(user_msg.role, MessageRole::User);
    assert_eq!(user_msg.content, "What is the status of node 1?");
    assert!(user_msg.message_digest.is_some());

    let assistant_msg = db
        .append_message(
            &conv.id,
            MessageRole::Assistant,
            "Node 1 is operating normally.",
        )
        .expect("append assistant message");
    assert_eq!(assistant_msg.role, MessageRole::Assistant);

    // 3. List messages
    let messages = db.list_messages(&conv.id).expect("list messages");
    assert_eq!(messages.len(), 2);
    assert_eq!(messages[0].id, user_msg.id);
    assert_eq!(messages[1].id, assistant_msg.id);

    // 4. List conversations
    let convs = db.list_conversations().expect("list conversations");
    assert_eq!(convs.len(), 1);
    assert_eq!(convs[0].id, conv.id);

    // 5. Delete conversation cascades
    db.delete_conversation(&conv.id)
        .expect("delete conversation");
    let after_delete_convs = db.list_conversations().expect("list");
    assert!(after_delete_convs.is_empty());
    let after_delete_msgs = db.list_messages(&conv.id).expect("list messages");
    assert!(after_delete_msgs.is_empty());
}

#[tokio::test]
async fn test_orchestrator_end_to_end_chat_workflow() {
    let mock_server = MockServer::start().await;

    let ndjson = "{\"message\":{\"role\":\"assistant\",\"content\":\"Gaia-OS \"},\"done\":false}\n{\"message\":{\"role\":\"assistant\",\"content\":\"online.\"},\"done\":true}\n";

    Mock::given(method("POST"))
        .and(path("/api/chat"))
        .respond_with(ResponseTemplate::new(200).set_body_raw(ndjson, "application/x-ndjson"))
        .mount(&mock_server)
        .await;

    let db = Arc::new(ChatDb::in_memory().unwrap());
    let creds = Arc::new(InMemoryCredentialStore::new());
    let audit = AuditLogger::in_memory().unwrap();
    let authority =
        ConfirmationAuthority::new(Duration::from_secs(60)).with_audit_logger(audit.clone());

    let ollama = OllamaAdapter::new(mock_server.uri(), "qwen2.5:3b".to_string());
    let openrouter = OpenRouterAdapter::new(
        "https://openrouter.ai/api/v1".to_string(),
        "anthropic/claude".to_string(),
        creds.clone(),
    );
    let cloud = CompatibleCloudAdapter::new(
        "https://api.openai.com/v1".to_string(),
        "gpt-4o".to_string(),
        creds.clone(),
    );

    let orchestrator =
        ChatOrchestrator::new(db.clone(), creds.clone(), authority.clone(), audit.clone())
            .with_ollama(ollama)
            .with_openrouter(openrouter)
            .with_compatible_cloud(cloud);

    // Create conversation
    let conv = db
        .create_conversation("Command Station", "ollama", "qwen2.5:3b")
        .unwrap();

    let events = Arc::new(Mutex::new(Vec::new()));
    let events_clone = events.clone();

    // Send chat message
    let response = orchestrator
        .send_message(&conv.id, "System status check", None, move |ev| {
            events_clone.lock().unwrap().push(ev);
        })
        .await
        .expect("orchestrator send message");

    assert_eq!(response, "Gaia-OS online.");

    // Verify messages saved to database
    let msgs = db.list_messages(&conv.id).unwrap();
    assert_eq!(msgs.len(), 2);
    assert_eq!(msgs[0].role, MessageRole::User);
    assert_eq!(msgs[0].content, "System status check");
    assert_eq!(msgs[1].role, MessageRole::Assistant);
    assert_eq!(msgs[1].content, "Gaia-OS online.");

    // Verify audit log recorded
    let logs = audit.query(&Default::default()).unwrap();
    assert!(logs
        .iter()
        .any(|l| l.action == gaia_audit::AuditAction::LocalSend));
}
