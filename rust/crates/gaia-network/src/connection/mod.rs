pub mod adapter;
pub mod authority;
pub mod digest;
pub mod linux_adapter;
pub mod mock_adapter;
pub mod service;
pub mod types;
pub mod windows_adapter;

pub use adapter::{AdapterError, NetworkConnectionAdapter};
pub use authority::{ConnectionAuthorityError, NetworkConnectionAuthority};
pub use digest::compute_action_digest;
pub use mock_adapter::{MockAdapterConfig, MockNetworkConnectionAdapter};
pub use service::{
    create_platform_connection_adapter, ConnectionServiceError, NetworkConnectionService,
};
pub use types::*;
