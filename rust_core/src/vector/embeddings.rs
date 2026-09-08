pub struct EmbeddingGenerator;

impl EmbeddingGenerator {
    pub fn new() -> Self {
        Self
    }

    pub fn generate(&self, text: &str) -> Vec<f32> {
        // Déterminisme basé sur le hash du texte (mock reproductible)
        use std::collections::hash_map::DefaultHasher;
        use std::hash::{Hash, Hasher};

        let mut embedding = Vec::with_capacity(768);
        let mut hasher = DefaultHasher::new();
        text.hash(&mut hasher);
        let seed = hasher.finish();

        for i in 0..768 {
            let mut h = DefaultHasher::new();
            seed.hash(&mut h);
            i.hash(&mut h);
            let hash = h.finish();
            let val = ((hash as f64) / (u64::MAX as f64)) as f32;
            embedding.push(val * 2.0 - 1.0); // [-1.0, 1.0]
        }

        // Normalisation L2
        let norm: f32 = embedding.iter().map(|x| x * x).sum::<f32>().sqrt();
        if norm > 0.0 {
            for x in &mut embedding {
                *x /= norm;
            }
        }

        embedding
    }
}

impl Default for EmbeddingGenerator {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_embedding_deterministic() {
        let gen = EmbeddingGenerator::new();
        let a = gen.generate("hello world");
        let b = gen.generate("hello world");
        assert_eq!(a, b);
    }

    #[test]
    fn test_embedding_different() {
        let gen = EmbeddingGenerator::new();
        let a = gen.generate("hello");
        let b = gen.generate("world");
        assert_ne!(a, b);
    }

    #[test]
    fn test_embedding_normalized() {
        let gen = EmbeddingGenerator::new();
        let emb = gen.generate("test");
        let norm: f32 = emb.iter().map(|x| x * x).sum::<f32>().sqrt();
        assert!((norm - 1.0).abs() < 0.01);
    }

    #[test]
    fn test_embedding_dimensions() {
        let gen = EmbeddingGenerator::new();
        let emb = gen.generate("test");
        assert_eq!(emb.len(), 768);
    }
}