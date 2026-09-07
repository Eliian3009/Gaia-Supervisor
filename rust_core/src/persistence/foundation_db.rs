use std::collections::HashMap;
use std::sync::Mutex;

pub struct FoundationDb {
    store: Mutex<HashMap<String, Vec<u8>>>,
}

impl FoundationDb {
    pub fn new() -> Self {
        Self {
            store: Mutex::new(HashMap::new()),
        }
    }

    pub fn set(&self, key: &str, value: Vec<u8>) {
        let mut store = self.store.lock().unwrap();
        store.insert(key.to_string(), value);
    }

    pub fn get(&self, key: &str) -> Option<Vec<u8>> {
        let store = self.store.lock().unwrap();
        store.get(key).cloned()
    }

    pub fn delete(&self, key: &str) -> bool {
        let mut store = self.store.lock().unwrap();
        store.remove(key).is_some()
    }

    pub fn count(&self) -> usize {
        let store = self.store.lock().unwrap();
        store.len()
    }

    pub fn clear(&self) {
        let mut store = self.store.lock().unwrap();
        store.clear();
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_db_new() {
        let db = FoundationDb::new();
        assert_eq!(db.count(), 0);
    }

    #[test]
    fn test_db_set_and_get() {
        let db = FoundationDb::new();
        db.set("key1", b"value1".to_vec());
        let result = db.get("key1");
        assert!(result.is_some());
        assert_eq!(result.unwrap(), b"value1");
    }

    #[test]
    fn test_db_get_nonexistent() {
        let db = FoundationDb::new();
        let result = db.get("nonexistent");
        assert!(result.is_none());
    }

    #[test]
    fn test_db_delete() {
        let db = FoundationDb::new();
        db.set("key1", b"value1".to_vec());
        assert!(db.delete("key1"));
        assert!(db.get("key1").is_none());
    }

    #[test]
    fn test_db_delete_nonexistent() {
        let db = FoundationDb::new();
        assert!(!db.delete("nonexistent"));
    }

    #[test]
    fn test_db_count() {
        let db = FoundationDb::new();
        db.set("key1", b"value1".to_vec());
        db.set("key2", b"value2".to_vec());
        assert_eq!(db.count(), 2);
    }

    #[test]
    fn test_db_clear() {
        let db = FoundationDb::new();
        db.set("key1", b"value1".to_vec());
        db.set("key2", b"value2".to_vec());
        db.clear();
        assert_eq!(db.count(), 0);
    }

    #[test]
    fn test_db_overwrite() {
        let db = FoundationDb::new();
        db.set("key1", b"value1".to_vec());
        db.set("key1", b"value2".to_vec());
        assert_eq!(db.get("key1").unwrap(), b"value2");
        assert_eq!(db.count(), 1);
    }

    #[test]
    fn test_db_binary_data() {
        let db = FoundationDb::new();
        let binary_data: Vec<u8> = (0..255).collect();
        db.set("binary", binary_data.clone());
        assert_eq!(db.get("binary").unwrap(), binary_data);
    }
}