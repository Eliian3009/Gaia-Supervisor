//! Module WebSocket pour Gaia-Opal.
//!
//! Gère les connexions WebSocket pour le temps réel :
//! - Notifications push
//! - Chat bidirectionnel
//! - Alertes système

use axum::extract::ws::{Message, WebSocket};
use futures_util::{SinkExt, StreamExt};
use std::sync::Arc;
use tokio::sync::broadcast;

/// Canal de broadcast pour les messages WebSocket
#[derive(Clone)]
pub struct WsEvent {
    pub topic: String,
    pub payload: String,
}

/// Diffuseur de messages WebSocket
pub struct WsBroadcaster {
    tx: broadcast::Sender<WsEvent>,
}

impl WsBroadcaster {
    pub fn new(capacity: usize) -> Self {
        let (tx, _) = broadcast::channel(capacity);
        Self { tx }
    }

    /// Diffuse un message à tous les abonnés
    pub fn broadcast(&self, event: WsEvent) -> usize {
        match self.tx.send(event) {
            Ok(n) => n,
            Err(_) => 0,
        }
    }

    /// Crée un nouvel abonnement
    pub fn subscribe(&self) -> broadcast::Receiver<WsEvent> {
        self.tx.subscribe()
    }

    /// Nombre d'abonnés actuel
    pub fn subscriber_count(&self) -> usize {
        self.tx.receiver_count()
    }
}

/// Gére une connexion WebSocket client
pub async fn handle_socket(mut socket: WebSocket, broadcaster: Arc<WsBroadcaster>) {
    let mut rx = broadcaster.subscribe();

    let (mut sender, mut receiver) = socket.split();

    // Tâche d'envoi : diffuse les messages du canal vers le client
    let send_task = tokio::spawn(async move {
        while let Ok(event) = rx.recv().await {
            let json = serde_json::json!({
                "topic": event.topic,
                "payload": event.payload,
                "timestamp": chrono::Utc::now().to_rfc3339(),
            });
            if sender.send(Message::Text(json.to_string())).await.is_err() {
                break;
            }
        }
    });

    // Tâche de réception : lit les messages du client
    while let Some(Ok(msg)) = receiver.next().await {
        match msg {
            Message::Text(text) => {
                tracing::debug!("WS reçu: {}", text);
                // Echo pour le ping
                if text == "ping" {
                    broadcaster.broadcast(WsEvent {
                        topic: "pong".to_string(),
                        payload: "pong".to_string(),
                    });
                }
            }
            Message::Close(_) => break,
            _ => {}
        }
    }

    send_task.abort();
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_broadcaster_new() {
        let broadcaster = WsBroadcaster::new(100);
        assert_eq!(broadcaster.subscriber_count(), 0);
    }

    #[test]
    fn test_broadcaster_subscribe() {
        let broadcaster = WsBroadcaster::new(100);
        let _rx = broadcaster.subscribe();
        assert_eq!(broadcaster.subscriber_count(), 1);
    }

    #[test]
    fn test_broadcaster_broadcast() {
        let broadcaster = WsBroadcaster::new(100);
        let mut rx = broadcaster.subscribe();
        assert_eq!(broadcaster.subscriber_count(), 1);

        let count = broadcaster.broadcast(WsEvent {
            topic: "test".to_string(),
            payload: "hello".to_string(),
        });
        assert_eq!(count, 1);

        let msg = rx.try_recv().unwrap();
        assert_eq!(msg.topic, "test");
        assert_eq!(msg.payload, "hello");
    }
}
