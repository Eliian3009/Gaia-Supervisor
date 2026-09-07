//! Middleware d'authentification JWT pour Axum.
//!
//! Vérifie le token JWT sur les routes protégées.
//! Les routes publiques (`/health`, `/security/token`) sont exemptées.

use axum::{
    extract::{Request, State},
    http::{header, StatusCode},
    middleware::Next,
    response::Response,
};
use std::sync::Arc;

use crate::security::auth::Auth;

const PUBLIC_PATHS: &[&str] = &["/health", "/security/token", "/mesh/devices"];

#[derive(Clone)]
pub struct AuthState {
    pub auth: Auth,
    pub secret: Arc<Vec<u8>>,
}

pub async fn auth_middleware(
    State(state): State<AuthState>,
    request: Request,
    next: Next,
) -> Result<Response, StatusCode> {
    let path = request.uri().path();

    // Routes publiques — pas d'auth nécessaire
    if PUBLIC_PATHS.iter().any(|p| path.starts_with(p)) {
        return Ok(next.run(request).await);
    }

    // Vérifier le header Authorization
    let auth_header = request
        .headers()
        .get(header::AUTHORIZATION)
        .and_then(|h| h.to_str().ok());

    match auth_header {
        Some(header) if header.starts_with("Bearer ") => {
            let token = &header[7..];
            match state.auth.verify_token(token, &state.secret) {
                Ok(claims) => {
                    tracing::debug!("Auth OK: sub={}, role={}", claims.sub, claims.role);
                    Ok(next.run(request).await)
                }
                Err(e) => {
                    tracing::warn!("Auth échec: {}", e);
                    Err(StatusCode::UNAUTHORIZED)
                }
            }
        }
        _ => {
            tracing::warn!("Auth manquante pour {}", path);
            Err(StatusCode::UNAUTHORIZED)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_public_paths() {
        assert!(PUBLIC_PATHS.contains(&"/health"));
        assert!(PUBLIC_PATHS.contains(&"/security/token"));
        assert!(PUBLIC_PATHS.contains(&"/mesh/devices"));
        assert!(!PUBLIC_PATHS.contains(&"/vector/search"));
        assert!(!PUBLIC_PATHS.contains(&"/persistence/get"));
    }
}
