use lru::LruCache;
use std::num::NonZeroUsize;

pub struct EmbeddingCache {
    cache: LruCache<String, Vec<f32>>,
}

impl EmbeddingCache {
    pub fn new(capacity: usize) -> Self {
        Self {
            cache: LruCache::new(NonZeroUsize::new(capacity).unwrap()),
        }
    }

    pub fn get(&mut self, key: &str) -> Option<&Vec<f32>> {
        self.cache.get(key)
    }

    pub fn put(&mut self, key: String, value: Vec<f32>) {
        self.cache.put(key, value);
    }

    pub fn len(&self) -> usize {
        self.cache.len()
    }

    pub fn is_empty(&self) -> bool {
        self.cache.is_empty()
    }
}