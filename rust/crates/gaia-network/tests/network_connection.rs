use gaia_audit::{AuditAction, AuditFilter, AuditLogger, AuditOutcome};
use gaia_network::connection::mock_adapter::MockAdapterConfig;
use gaia_network::connection::{
    compute_action_digest, MockNetworkConnectionAdapter, NetworkConnectionAction,
    NetworkConnectionDecision, NetworkConnectionDraftRequest, NetworkConnectionService,
    NetworkConnectionTarget, NetworkTargetKind, PlatformSupportLevel,
};

fn wifi_target(id: &str, name: &str) -> NetworkConnectionTarget {
    NetworkConnectionTarget {
        target_id: id.to_string(),
        target_kind: NetworkTargetKind::Wifi,
        display_name: name.to_string(),
        interface_name: Some("wlan0".to_string()),
        mac_address: None,
    }
}

fn bt_target(id: &str, name: &str) -> NetworkConnectionTarget {
    NetworkConnectionTarget {
        target_id: id.to_string(),
        target_kind: NetworkTargetKind::Bluetooth,
        display_name: name.to_string(),
        interface_name: None,
        mac_address: Some("AA:BB:CC:DD:EE:FF".to_string()),
    }
}

#[test]
fn test_mock_adapter_successful_wifi_connect_with_trust0_flow() {
    let audit = AuditLogger::in_memory().expect("audit");
    let adapter = MockNetworkConnectionAdapter::new(MockAdapterConfig::success_all());
    let service = NetworkConnectionService::new(Box::new(adapter)).with_audit_logger(audit.clone());

    let target = wifi_target("wifi-gaia-lab", "Gaia-Lab-Secure");
    let preview = service
        .preview_action(NetworkConnectionAction::WifiConnect, target.clone())
        .expect("preview");
    assert!(preview.is_supported);
    assert!(preview.permission_granted);
    assert_eq!(preview.action, NetworkConnectionAction::WifiConnect);
    assert_eq!(preview.target.target_id, "wifi-gaia-lab");

    let draft = service
        .request_draft(NetworkConnectionDraftRequest {
            action: NetworkConnectionAction::WifiConnect,
            target: target.clone(),
            action_digest: preview.action_digest.clone(),
        })
        .expect("draft");

    assert!(!draft.token.is_empty());
    assert_eq!(draft.action_digest, preview.action_digest);

    let result = service
        .confirm_and_execute(NetworkConnectionDecision {
            token: draft.token,
            action: NetworkConnectionAction::WifiConnect,
            target,
            action_digest: preview.action_digest,
            confirmed: true,
        })
        .expect("execute");

    assert!(result.success);
    assert_eq!(result.action, NetworkConnectionAction::WifiConnect);

    let entries = audit.query(&AuditFilter::default()).expect("audit query");
    assert!(entries
        .iter()
        .any(|e| e.action == AuditAction::NetworkConnectionExecuted));
    assert!(entries
        .iter()
        .all(|e| { e.details.get("password").is_none() && e.details.get("secret").is_none() }));
}

#[test]
fn test_wrong_target_rejected_on_confirm() {
    let audit = AuditLogger::in_memory().expect("audit");
    let adapter = MockNetworkConnectionAdapter::new(MockAdapterConfig::success_all());
    let service = NetworkConnectionService::new(Box::new(adapter)).with_audit_logger(audit.clone());

    let target = wifi_target("wifi-correct", "Correct-Network");
    let preview = service
        .preview_action(NetworkConnectionAction::WifiConnect, target.clone())
        .expect("preview");

    let draft = service
        .request_draft(NetworkConnectionDraftRequest {
            action: NetworkConnectionAction::WifiConnect,
            target: target.clone(),
            action_digest: preview.action_digest,
        })
        .expect("draft");

    let wrong_target = wifi_target("wifi-wrong", "Wrong-Network");
    let digest = compute_action_digest(&NetworkConnectionAction::WifiConnect, &wrong_target);

    let err = service
        .confirm_and_execute(NetworkConnectionDecision {
            token: draft.token,
            action: NetworkConnectionAction::WifiConnect,
            target: wrong_target,
            action_digest: digest,
            confirmed: true,
        })
        .expect_err("must reject wrong target");

    assert!(
        err.to_string().to_lowercase().contains("target")
            || err.to_string().to_lowercase().contains("digest")
            || err.to_string().to_lowercase().contains("mismatch")
    );

    let entries = audit.query(&AuditFilter::default()).expect("audit");
    assert!(entries.iter().any(|e| {
        e.action == AuditAction::NetworkConnectionTargetMismatchRejected
            && e.outcome == AuditOutcome::Denied
    }));
}

#[test]
fn test_expired_token_rejected() {
    let audit = AuditLogger::in_memory().expect("audit");
    let adapter = MockNetworkConnectionAdapter::new(MockAdapterConfig::success_all());
    let service = NetworkConnectionService::new(Box::new(adapter)).with_audit_logger(audit.clone());

    let target = wifi_target("wifi-expire", "Expire-Net");
    let preview = service
        .preview_action(NetworkConnectionAction::WifiDisconnect, target.clone())
        .expect("preview");

    let draft = service
        .request_draft(NetworkConnectionDraftRequest {
            action: NetworkConnectionAction::WifiDisconnect,
            target: target.clone(),
            action_digest: preview.action_digest.clone(),
        })
        .expect("draft");

    service.force_expire_token(&draft.token);

    let err = service
        .confirm_and_execute(NetworkConnectionDecision {
            token: draft.token,
            action: NetworkConnectionAction::WifiDisconnect,
            target,
            action_digest: preview.action_digest,
            confirmed: true,
        })
        .expect_err("expired token");

    assert!(err.to_string().to_lowercase().contains("expir"));

    let entries = audit.query(&AuditFilter::default()).expect("audit");
    assert!(entries
        .iter()
        .any(|e| e.action == AuditAction::NetworkConnectionTokenExpired));
}

#[test]
fn test_replay_token_rejected() {
    let audit = AuditLogger::in_memory().expect("audit");
    let adapter = MockNetworkConnectionAdapter::new(MockAdapterConfig::success_all());
    let service = NetworkConnectionService::new(Box::new(adapter)).with_audit_logger(audit.clone());

    let target = bt_target("bt-headset", "Gaia Headset");
    let preview = service
        .preview_action(NetworkConnectionAction::BluetoothPair, target.clone())
        .expect("preview");

    let draft = service
        .request_draft(NetworkConnectionDraftRequest {
            action: NetworkConnectionAction::BluetoothPair,
            target: target.clone(),
            action_digest: preview.action_digest.clone(),
        })
        .expect("draft");

    let decision = NetworkConnectionDecision {
        token: draft.token.clone(),
        action: NetworkConnectionAction::BluetoothPair,
        target: target.clone(),
        action_digest: preview.action_digest.clone(),
        confirmed: true,
    };

    service
        .confirm_and_execute(decision.clone())
        .expect("first use");

    let err = service.confirm_and_execute(decision).expect_err("replay");

    assert!(err.to_string().contains("consumed") || err.to_string().contains("replay"));

    let entries = audit.query(&AuditFilter::default()).expect("audit");
    assert!(entries
        .iter()
        .any(|e| e.action == AuditAction::NetworkConnectionTokenReplayRejected));
}

#[test]
fn test_permission_denied_on_preview() {
    let audit = AuditLogger::in_memory().expect("audit");
    let adapter = MockNetworkConnectionAdapter::new(MockAdapterConfig::permission_denied());
    let service = NetworkConnectionService::new(Box::new(adapter)).with_audit_logger(audit.clone());

    let target = wifi_target("wifi-perm", "Perm-Net");
    let preview = service
        .preview_action(NetworkConnectionAction::WifiConnect, target)
        .expect("preview still returns");

    assert!(!preview.permission_granted);
    assert!(!preview.is_confirmable);

    let entries = audit.query(&AuditFilter::default()).expect("audit");
    assert!(entries
        .iter()
        .any(|e| e.action == AuditAction::NetworkConnectionPermissionDenied));
}

#[test]
fn test_unsupported_platform_truthful() {
    let audit = AuditLogger::in_memory().expect("audit");
    let adapter = MockNetworkConnectionAdapter::new(MockAdapterConfig::unsupported_platform());
    let service = NetworkConnectionService::new(Box::new(adapter)).with_audit_logger(audit.clone());

    let caps = service.get_capabilities().expect("capabilities");
    assert_eq!(caps.platform, "mock-unsupported");
    assert_eq!(caps.support_level, PlatformSupportLevel::NotSupported);

    let target = wifi_target("wifi-uns", "Unsupported");
    let preview = service
        .preview_action(NetworkConnectionAction::WifiConnect, target.clone())
        .expect("preview");

    assert!(!preview.is_supported);
    assert!(!preview.is_confirmable);

    let err = service
        .request_draft(NetworkConnectionDraftRequest {
            action: NetworkConnectionAction::WifiConnect,
            target,
            action_digest: preview.action_digest,
        })
        .expect_err("draft must fail on unsupported");

    assert!(err.to_string().to_lowercase().contains("support"));

    let entries = audit.query(&AuditFilter::default()).expect("audit");
    assert!(entries
        .iter()
        .any(|e| e.action == AuditAction::NetworkConnectionUnsupported));
}

#[test]
fn test_secret_redaction_in_audit_and_preview() {
    let audit = AuditLogger::in_memory().expect("audit");
    let adapter = MockNetworkConnectionAdapter::new(MockAdapterConfig::wifi_with_credential());
    let service = NetworkConnectionService::new(Box::new(adapter)).with_audit_logger(audit.clone());

    let target = wifi_target("wifi-secret", "Secret-SSID");
    let preview = service
        .preview_action(NetworkConnectionAction::WifiConnect, target.clone())
        .expect("preview");

    assert!(preview.credential_ref.is_some());
    let cred_ref = preview.credential_ref.as_ref().unwrap();
    assert_eq!(cred_ref.store_id, "gaia-network-wifi");
    assert!(!cred_ref.key_id.is_empty());
    assert!(!cred_ref.key_id.contains("SuperSecretPassword123"));

    let preview_json = serde_json::to_string(&preview).expect("serialize preview");
    assert!(!preview_json.contains("SuperSecretPassword123"));
    assert!(!preview_json.contains("password"));

    let draft = service
        .request_draft(NetworkConnectionDraftRequest {
            action: NetworkConnectionAction::WifiConnect,
            target: target.clone(),
            action_digest: preview.action_digest.clone(),
        })
        .expect("draft");

    service
        .confirm_and_execute(NetworkConnectionDecision {
            token: draft.token,
            action: NetworkConnectionAction::WifiConnect,
            target,
            action_digest: preview.action_digest,
            confirmed: true,
        })
        .expect("execute");

    let entries = audit.query(&AuditFilter::default()).expect("audit");
    for entry in entries {
        let details_json = serde_json::to_string(&entry.details).expect("details json");
        assert!(!details_json.contains("SuperSecretPassword123"));
        assert!(
            entry.details.get("password").is_none(),
            "audit must not contain password field"
        );
    }
}

#[test]
fn test_action_mismatch_rejected_on_confirm() {
    let audit = AuditLogger::in_memory().expect("audit");
    let adapter = MockNetworkConnectionAdapter::new(MockAdapterConfig::success_all());
    let service = NetworkConnectionService::new(Box::new(adapter)).with_audit_logger(audit.clone());

    let target = wifi_target("wifi-action", "Action-Net");
    let preview = service
        .preview_action(NetworkConnectionAction::WifiConnect, target.clone())
        .expect("preview");

    let draft = service
        .request_draft(NetworkConnectionDraftRequest {
            action: NetworkConnectionAction::WifiConnect,
            target: target.clone(),
            action_digest: preview.action_digest.clone(),
        })
        .expect("draft");

    let wrong_digest = compute_action_digest(&NetworkConnectionAction::WifiDisconnect, &target);

    let err = service
        .confirm_and_execute(NetworkConnectionDecision {
            token: draft.token,
            action: NetworkConnectionAction::WifiDisconnect,
            target,
            action_digest: wrong_digest,
            confirmed: true,
        })
        .expect_err("action mismatch");

    assert!(
        err.to_string().to_lowercase().contains("action")
            || err.to_string().to_lowercase().contains("digest")
            || err.to_string().to_lowercase().contains("mismatch")
    );

    let entries = audit.query(&AuditFilter::default()).expect("audit");
    assert!(entries
        .iter()
        .any(|e| e.action == AuditAction::NetworkConnectionActionMismatchRejected));
}
