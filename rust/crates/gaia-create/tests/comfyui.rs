//! gaia-create tests against a mocked ComfyUI HTTP surface (wiremock).
//! Verifies truthful unavailability, prompt validation and successful
//! submission shape.

use gaia_create::{generate_image, probe_comfyui, ImageGenerationRequest};
use serde_json::json;
use wiremock::matchers::{method, path};
use wiremock::{Mock, MockServer, ResponseTemplate};

#[tokio::test]
async fn unavailable_comfyui_reports_truthful_refusal() {
    // No server at this port — connection refused.
    let result = generate_image(
        "http://127.0.0.1:59999",
        &ImageGenerationRequest {
            prompt: "test".into(),
            width: 512,
            height: 512,
            steps: 10,
        },
    )
    .await;

    match result {
        Err(gaia_create::CreateError::Unavailable(msg)) => {
            assert!(msg.contains("NON DISPONIBLE") || !msg.is_empty());
        }
        other => panic!("expected Unavailable, got {other:?}"),
    }
}

#[tokio::test]
async fn empty_prompt_is_invalid_before_any_call() {
    let result = generate_image(
        "http://127.0.0.1:59998",
        &ImageGenerationRequest {
            prompt: "  ".into(),
            width: 64,
            height: 64,
            steps: 4,
        },
    )
    .await;
    assert!(matches!(result, Err(gaia_create::CreateError::Invalid(_))));
}

#[tokio::test]
async fn successful_submission_returns_prompt_id() {
    let server = MockServer::start().await;

    // /system_stats -> alive
    Mock::given(method("GET"))
        .and(path("/system_stats"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({"system": {}})))
        .mount(&server)
        .await;

    // /object_info/CheckpointLoaderSimple -> one model available
    Mock::given(method("GET"))
        .and(path("/object_info/CheckpointLoaderSimple"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({
            "CheckpointLoaderSimple": {
                "input": { "required": { "ckpt_name": [["model.safetensors", {"safetensors": {}}]] } }
            }
        })))
        .mount(&server)
        .await;

    // /prompt -> accepted with id
    Mock::given(method("POST"))
        .and(path("/prompt"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({
            "prompt_id": "abc-123", "number": 1
        })))
        .mount(&server)
        .await;

    let result = generate_image(
        &server.uri(),
        &ImageGenerationRequest {
            prompt: "un chat cuivre".into(),
            width: 256,
            height: 256,
            steps: 8,
        },
    )
    .await
    .expect("should succeed against mock");

    assert!(result.success);
    assert_eq!(result.job_id.as_deref(), Some("abc-123"));
}

#[tokio::test]
async fn probe_reports_alive_and_dead_correctly() {
    let dead = probe_comfyui("http://127.0.0.1:59997").await;
    assert!(!dead.available);
    assert!(dead.detail.is_some());

    let server = MockServer::start().await;
    Mock::given(method("GET"))
        .and(path("/system_stats"))
        .respond_with(ResponseTemplate::new(200).set_body_json(json!({})))
        .mount(&server)
        .await;
    let alive = probe_comfyui(&server.uri()).await;
    assert!(alive.available);
}
