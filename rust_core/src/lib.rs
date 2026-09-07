//! Gaia-Opal Rust Core
//! 
//! Provides high-performance services for the Gaia-Opal ecosystem:
//! - Mesh networking (NATS, TCP/UDP, device discovery)
//! - Vector store (Qdrant client, embedding cache)
//! - Security (TLS, encryption, JWT)
//! - Persistence (Foundation DB simulation)
//! - Network utilities (ping, TCP, UDP)
//! - System monitoring (CPU, RAM, disk)

pub mod cli;
pub mod mesh;
pub mod vector;
pub mod security;
pub mod persistence;
pub mod network;
pub mod system;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");
pub const NAME: &str = env!("CARGO_PKG_NAME");