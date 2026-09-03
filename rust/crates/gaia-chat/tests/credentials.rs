use gaia_chat::credentials::{CredentialStore, InMemoryCredentialStore, KeyringCredentialStore};

#[test]
fn in_memory_store_round_trips_and_deletes_credentials() {
    let store = InMemoryCredentialStore::new();

    assert_eq!(store.get_credential("test_key").unwrap(), None);
    store.set_credential("test_key", "test_secret").unwrap();
    assert_eq!(
        store.get_credential("test_key").unwrap().as_deref(),
        Some("test_secret")
    );
    store.delete_credential("test_key").unwrap();
    assert_eq!(store.get_credential("test_key").unwrap(), None);
}

#[test]
fn keyring_round_trip_is_opt_in_for_machine_credentials() {
    if std::env::var_os("GAIA_RUN_KEYRING_TESTS").is_none() {
        return;
    }

    let store = KeyringCredentialStore::new("org.gaia.os.test");
    let key = "gaia-test-key";
    let secret = "gaia-test-secret";

    store.set_credential(key, secret).unwrap();
    assert_eq!(store.get_credential(key).unwrap().as_deref(), Some(secret));
    store.delete_credential(key).unwrap();
    assert_eq!(store.get_credential(key).unwrap(), None);
}
