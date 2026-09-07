pub struct HealthCheck;

impl HealthCheck {
    pub fn new() -> Self {
        Self
    }

    pub fn is_healthy(&self) -> bool {
        true
    }
}