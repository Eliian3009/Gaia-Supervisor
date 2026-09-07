use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct SearchRequest {
    pub query: String,
    pub top_k: usize,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct SearchResult {
    pub results: Vec<SearchResultItem>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct SearchResultItem {
    pub text: String,
    pub score: f32,
    pub source: Option<String>,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct IndexRequest {
    pub text: String,
    pub source: Option<String>,
}

pub struct QdrantClient {
    url: String,
    collection: String,
}

impl QdrantClient {
    pub fn new(url: &str, collection: &str) -> Self {
        Self {
            url: url.to_string(),
            collection: collection.to_string(),
        }
    }

    pub async fn search(&self, request: &SearchRequest) -> Result<SearchResult, String> {
        // TODO: Implement real Qdrant search
        Ok(SearchResult {
            results: vec![
                SearchResultItem {
                    text: "TRUST=0 est un principe de sécurité".to_string(),
                    score: 0.95,
                    source: Some("docs".to_string()),
                },
                SearchResultItem {
                    text: "Gaia-Opal est une IA locale".to_string(),
                    score: 0.85,
                    source: Some("docs".to_string()),
                },
            ],
        })
    }

    pub async fn index(&self, request: &IndexRequest) -> Result<(), String> {
        // TODO: Implement real Qdrant indexing
        Ok(())
    }
}