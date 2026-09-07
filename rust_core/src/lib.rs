pub mod cli;
pub mod mesh;
pub mod vector;
pub mod security;
pub mod persistence;
pub mod network;
pub mod system;
pub mod ws;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");
pub const NAME: &str = env!("CARGO_PKG_NAME");
