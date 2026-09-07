pub struct EmbeddingGenerator;

impl EmbeddingGenerator {
    pub fn new() -> Self {
        Self
    }

    pub fn generate(&self, text: &str) -> Vec<f32> {
        // TODO: Implement real embedding generation
        vec![0.1; 768]
    }
}