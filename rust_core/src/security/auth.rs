use jsonwebtoken::{decode, encode, Algorithm, DecodingKey, EncodingKey, Header, Validation};
use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct Claims {
    pub sub: String,
    pub exp: usize,
    pub role: String,
}

#[derive(Clone)]
pub struct Auth;

impl Auth {
    pub fn new() -> Self {
        Self
    }

    pub fn generate_token(
        &self,
        subject: &str,
        role: &str,
        secret: &[u8],
    ) -> Result<String, String> {
        let claims = Claims {
            sub: subject.to_string(),
            exp: 10000000000,
            role: role.to_string(),
        };
        encode(
            &Header::default(),
            &claims,
            &EncodingKey::from_secret(secret),
        )
        .map_err(|e| e.to_string())
    }

    pub fn verify_token(&self, token: &str, secret: &[u8]) -> Result<Claims, String> {
        decode::<Claims>(
            token,
            &DecodingKey::from_secret(secret),
            &Validation::default(),
        )
        .map(|data| data.claims)
        .map_err(|e| e.to_string())
    }
}