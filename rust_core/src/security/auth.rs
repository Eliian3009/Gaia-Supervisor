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

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_auth_new() {
        let auth = Auth::new();
        let token = auth.generate_token("user1", "admin", b"secret");
        assert!(token.is_ok());
    }

    #[test]
    fn test_generate_and_verify_token() {
        let auth = Auth::new();
        let secret = b"test-secret-key";
        let token = auth.generate_token("user1", "admin", secret).unwrap();
        let claims = auth.verify_token(&token, secret).unwrap();
        assert_eq!(claims.sub, "user1");
        assert_eq!(claims.role, "admin");
    }

    #[test]
    fn test_verify_invalid_token() {
        let auth = Auth::new();
        let result = auth.verify_token("invalid.token.here", b"secret");
        assert!(result.is_err());
    }

    #[test]
    fn test_verify_wrong_secret() {
        let auth = Auth::new();
        let token = auth.generate_token("user1", "admin", b"secret1").unwrap();
        let result = auth.verify_token(&token, b"secret2");
        assert!(result.is_err());
    }

    #[test]
    fn test_token_contains_role() {
        let auth = Auth::new();
        let secret = b"gaia-secret";
        let token = auth.generate_token("admin_user", "superadmin", secret).unwrap();
        let claims = auth.verify_token(&token, secret).unwrap();
        assert_eq!(claims.role, "superadmin");
        assert_eq!(claims.sub, "admin_user");
    }

    #[test]
    fn test_token_unique_per_subject() {
        let auth = Auth::new();
        let secret = b"gaia-secret";
        let token1 = auth.generate_token("user1", "admin", secret).unwrap();
        let token2 = auth.generate_token("user2", "admin", secret).unwrap();
        assert_ne!(token1, token2);
    }
}