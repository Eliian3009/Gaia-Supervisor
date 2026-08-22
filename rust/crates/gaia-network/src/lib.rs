pub mod collector;
pub mod connection;
pub mod evaluator;
pub mod service;
pub mod types;

pub use collector::{MockNetworkCollector, NetworkCollector, NetworkError, SysinfoNetworkCollector};
pub use connection::{
    compute_action_digest, create_platform_connection_adapter, ConnectionServiceError,
    NetworkConnectionAction, NetworkConnectionCapabilities, NetworkConnectionDecision,
    NetworkConnectionDraft, NetworkConnectionDraftRequest, NetworkConnectionPreview,
    NetworkConnectionResult, NetworkConnectionService, NetworkConnectionTarget,
    NetworkTargetKind, PlatformSupportLevel,
};
pub use evaluator::evaluate_network_health;
pub use service::{NetworkService, NetworkTelemetrySummary};
pub use types::*;
