use std::collections::HashMap;

pub struct EmbeddingCache {
    capacity: usize,
    store: HashMap<String, Vec<f32>>,
    order: Vec<String>,
}

impl EmbeddingCache {
    pub fn new(capacity: usize) -> Self {
        Self {
            capacity,
            store: HashMap::new(),
            order: Vec::new(),
        }
    }

    pub fn get(&self, key: &str) -> Option<&Vec<f32>> {
        self.store.get(key)
    }

    pub fn put(&mut self, key: String, value: Vec<f32>) {
        if self.capacity == 0 {
            return;
        }
        if self.store.contains_key(&key) {
            self.store.insert(key.clone(), value);
            self.order.retain(|k| k != &key);
            self.order.push(key);
            return;
        }
        if self.order.len() >= self.capacity {
            if let Some(oldest) = self.order.first() {
                let oldest = oldest.clone();
                self.store.remove(&oldest);
                self.order.remove(0);
            }
        }
        self.store.insert(key.clone(), value);
        self.order.push(key);
    }

    pub fn len(&self) -> usize {
        self.store.len()
    }

    pub fn is_empty(&self) -> bool {
        self.store.is_empty()
    }

    pub fn clear(&mut self) {
        self.store.clear();
        self.order.clear();
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_cache_new() {
        let cache = EmbeddingCache::new(10);
        assert_eq!(cache.len(), 0);
        assert!(cache.is_empty());
    }

    #[test]
    fn test_cache_put_and_get() {
        let mut cache = EmbeddingCache::new(10);
        cache.put("key1".to_string(), vec![0.1, 0.2, 0.3]);
        assert_eq!(cache.len(), 1);
        assert!(cache.get("key1").is_some());
    }

    #[test]
    fn test_cache_get_nonexistent() {
        let cache = EmbeddingCache::new(10);
        assert!(cache.get("nonexistent").is_none());
    }

    #[test]
    fn test_cache_eviction() {
        let mut cache = EmbeddingCache::new(2);
        cache.put("a".to_string(), vec![1.0]);
        cache.put("b".to_string(), vec![2.0]);
        cache.put("c".to_string(), vec![3.0]); // Evicts "a"
        assert_eq!(cache.len(), 2);
        assert!(cache.get("a").is_none());
        assert!(cache.get("b").is_some());
        assert!(cache.get("c").is_some());
    }

    #[test]
    fn test_cache_update_existing() {
        let mut cache = EmbeddingCache::new(10);
        cache.put("key1".to_string(), vec![0.1]);
        cache.put("key1".to_string(), vec![0.2]);
        assert_eq!(cache.len(), 1);
    }

    #[test]
    fn test_cache_clear() {
        let mut cache = EmbeddingCache::new(10);
        cache.put("a".to_string(), vec![1.0]);
        cache.put("b".to_string(), vec![2.0]);
        cache.clear();
        assert!(cache.is_empty());
        assert_eq!(cache.len(), 0);
    }

    #[test]
    fn test_cache_zero_capacity() {
        let mut cache = EmbeddingCache::new(0);
        cache.put("a".to_string(), vec![1.0]);
        assert_eq!(cache.len(), 0);
    }
}