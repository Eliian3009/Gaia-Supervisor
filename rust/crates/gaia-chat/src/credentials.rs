use crate::ChatError;
use std::collections::HashMap;
use std::sync::{Arc, Mutex};

pub trait CredentialStore: Send + Sync {
    fn get_credential(&self, key: &str) -> Result<Option<String>, ChatError>;
    fn set_credential(&self, key: &str, secret: &str) -> Result<(), ChatError>;
    fn delete_credential(&self, key: &str) -> Result<(), ChatError>;
    fn has_credential(&self, key: &str) -> Result<bool, ChatError> {
        Ok(self.get_credential(key)?.is_some())
    }
}

/// In-memory credential store (used for tests and environments without OS keyring)
#[derive(Clone, Default)]
pub struct InMemoryCredentialStore {
    store: Arc<Mutex<HashMap<String, String>>>,
}

impl InMemoryCredentialStore {
    pub fn new() -> Self {
        Self {
            store: Arc::new(Mutex::new(HashMap::new())),
        }
    }
}

impl CredentialStore for InMemoryCredentialStore {
    fn get_credential(&self, key: &str) -> Result<Option<String>, ChatError> {
        let map = self.store.lock().map_err(|e| ChatError::Credential(e.to_string()))?;
        Ok(map.get(key).cloned())
    }

    fn set_credential(&self, key: &str, secret: &str) -> Result<(), ChatError> {
        let mut map = self.store.lock().map_err(|e| ChatError::Credential(e.to_string()))?;
        map.insert(key.to_string(), secret.to_string());
        Ok(())
    }

    fn delete_credential(&self, key: &str) -> Result<(), ChatError> {
        let mut map = self.store.lock().map_err(|e| ChatError::Credential(e.to_string()))?;
        map.remove(key);
        Ok(())
    }
}

/// System credential store adapter interface (falls back to memory store when OS keyring unavailable)
#[derive(Clone)]
pub struct OsCredentialAdapter {
    inner: Arc<dyn CredentialStore>,
}

impl OsCredentialAdapter {
    pub fn in_memory() -> Self {
        Self {
            inner: Arc::new(InMemoryCredentialStore::new()),
        }
    }

    pub fn new(store: Arc<dyn CredentialStore>) -> Self {
        Self { inner: store }
    }
}

impl CredentialStore for OsCredentialAdapter {
    fn get_credential(&self, key: &str) -> Result<Option<String>, ChatError> {
        self.inner.get_credential(key)
    }

    fn set_credential(&self, key: &str, secret: &str) -> Result<(), ChatError> {
        self.inner.set_credential(key, secret)
    }

    fn delete_credential(&self, key: &str) -> Result<(), ChatError> {
        self.inner.delete_credential(key)
    }
}
