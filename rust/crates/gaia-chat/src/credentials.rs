use crate::ChatError;
use keyring::Entry;
use std::collections::HashMap;
use std::sync::{Arc, Mutex};

const KEYRING_SERVICE: &str = "org.gaia.os.desktop";

pub trait CredentialStore: Send + Sync {
    fn get_credential(&self, key: &str) -> Result<Option<String>, ChatError>;
    fn set_credential(&self, key: &str, secret: &str) -> Result<(), ChatError>;
    fn delete_credential(&self, key: &str) -> Result<(), ChatError>;
    fn has_credential(&self, key: &str) -> Result<bool, ChatError> {
        Ok(self.get_credential(key)?.is_some())
    }
}

impl<T: CredentialStore + ?Sized> CredentialStore for Arc<T> {
    fn get_credential(&self, key: &str) -> Result<Option<String>, ChatError> {
        (**self).get_credential(key)
    }

    fn set_credential(&self, key: &str, secret: &str) -> Result<(), ChatError> {
        (**self).set_credential(key, secret)
    }

    fn delete_credential(&self, key: &str) -> Result<(), ChatError> {
        (**self).delete_credential(key)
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
        let map = self
            .store
            .lock()
            .map_err(|e| ChatError::Credential(e.to_string()))?;
        Ok(map.get(key).cloned())
    }

    fn set_credential(&self, key: &str, secret: &str) -> Result<(), ChatError> {
        let mut map = self
            .store
            .lock()
            .map_err(|e| ChatError::Credential(e.to_string()))?;
        map.insert(key.to_string(), secret.to_string());
        Ok(())
    }

    fn delete_credential(&self, key: &str) -> Result<(), ChatError> {
        let mut map = self
            .store
            .lock()
            .map_err(|e| ChatError::Credential(e.to_string()))?;
        map.remove(key);
        Ok(())
    }
}

/// Credential store backed by the platform's secure credential manager.
///
/// `keyring` selects Windows Credential Manager, macOS Keychain, or Secret
/// Service on Linux. If that backend is unavailable, the error is returned to
/// the caller; credentials are never silently downgraded to memory/plaintext.
#[derive(Clone, Debug)]
pub struct KeyringCredentialStore {
    service: String,
}

impl Default for KeyringCredentialStore {
    fn default() -> Self {
        Self {
            service: KEYRING_SERVICE.to_string(),
        }
    }
}

impl KeyringCredentialStore {
    pub fn new(service: impl Into<String>) -> Self {
        Self {
            service: service.into(),
        }
    }

    fn entry(&self, key: &str) -> Result<Entry, ChatError> {
        Entry::new(&self.service, key)
            .map_err(|error| ChatError::Credential(format!("secure credential store: {error}")))
    }
}

impl CredentialStore for KeyringCredentialStore {
    fn get_credential(&self, key: &str) -> Result<Option<String>, ChatError> {
        match self.entry(key)?.get_password() {
            Ok(secret) => Ok(Some(secret)),
            Err(keyring::Error::NoEntry) => Ok(None),
            Err(error) => Err(ChatError::Credential(format!(
                "secure credential store: {error}"
            ))),
        }
    }

    fn set_credential(&self, key: &str, secret: &str) -> Result<(), ChatError> {
        self.entry(key)?
            .set_password(secret)
            .map_err(|error| ChatError::Credential(format!("secure credential store: {error}")))
    }

    fn delete_credential(&self, key: &str) -> Result<(), ChatError> {
        match self.entry(key)?.delete_credential() {
            Ok(()) | Err(keyring::Error::NoEntry) => Ok(()),
            Err(error) => Err(ChatError::Credential(format!(
                "secure credential store: {error}"
            ))),
        }
    }
}

/// Compatibility adapter that delegates to an injected credential store.
/// Production uses `KeyringCredentialStore`; tests may inject memory storage.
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
