use sha2::{Digest, Sha256};

use super::types::{NetworkConnectionAction, NetworkConnectionTarget};

pub fn compute_action_digest(
    action: &NetworkConnectionAction,
    target: &NetworkConnectionTarget,
) -> String {
    let payload = format!(
        "{}:{}:{}",
        action.as_str(),
        target.target_id,
        target.target_kind.as_str()
    );
    let hash = Sha256::digest(payload.as_bytes());
    format!("net0_{hash:x}")
}
