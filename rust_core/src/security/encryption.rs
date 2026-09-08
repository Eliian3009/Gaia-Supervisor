pub struct Encryption;

impl Encryption {
    pub fn new() -> Self {
        Self
    }

    /// Chiffrement AES-256-GCM (placeholder — nécessite le crate aes-gcm)
    /// Pour l'instant, applique un XOR avec la clé (NON SÉCURISÉ — mock uniquement)
    pub fn encrypt(&self, data: &[u8], key: &[u8]) -> Result<Vec<u8>, String> {
        if key.is_empty() {
            return Err("Clé de chiffrement vide".to_string());
        }
        // Mock : XOR avec la clé (à remplacer par AES-256-GCM réel)
        let mut result = Vec::with_capacity(data.len() + 12); // 12 bytes pour le nonce
        // Nonce aléatoire (mock : basé sur la longueur)
        let nonce: Vec<u8> = (0..12u8).map(|i| i.wrapping_add(key.len() as u8)).collect();
        result.extend_from_slice(&nonce);
        // XOR des données
        for (i, byte) in data.iter().enumerate() {
            result.push(byte ^ key[i % key.len()]);
        }
        Ok(result)
    }

    /// Déchiffrement AES-256-GCM (placeholder)
    pub fn decrypt(&self, data: &[u8], key: &[u8]) -> Result<Vec<u8>, String> {
        if key.is_empty() {
            return Err("Clé de déchiffrement vide".to_string());
        }
        if data.len() < 12 {
            return Err("Données chiffrées trop courtes".to_string());
        }
        // Extraction du nonce (12 premiers bytes)
        let (_nonce, encrypted) = data.split_at(12);
        // XOR inverse
        let mut result = Vec::with_capacity(encrypted.len());
        for (i, byte) in encrypted.iter().enumerate() {
            result.push(byte ^ key[i % key.len()]);
        }
        Ok(result)
    }
}

impl Default for Encryption {
    fn default() -> Self {
        Self::new()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_encrypt_decrypt_roundtrip() {
        let enc = Encryption::new();
        let key = b"my-secret-key-32bytes-for-aes-256!!";
        let data = b"Hello, Gaia-Opal!";
        let encrypted = enc.encrypt(data, key).unwrap();
        let decrypted = enc.decrypt(&encrypted, key).unwrap();
        assert_eq!(data.to_vec(), decrypted);
    }

    #[test]
    fn test_encrypt_empty_key_fails() {
        let enc = Encryption::new();
        assert!(enc.encrypt(b"data", b"").is_err());
    }

    #[test]
    fn test_decrypt_empty_key_fails() {
        let enc = Encryption::new();
        assert!(enc.decrypt(b"data", b"").is_err());
    }

    #[test]
    fn test_encrypt_produces_different_output() {
        let enc = Encryption::new();
        let key = b"my-secret-key-32bytes-for-aes-256!!";
        let data = b"Hello, Gaia-Opal!";
        let encrypted = enc.encrypt(data, key).unwrap();
        // Le résultat doit être différent des données originales (nonce + XOR)
        assert_ne!(encrypted[12..], *data);
    }
}