use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct PingRequest {
    pub host: String,
    pub port: u16,
    pub count: u32,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct PingResponse {
    pub sent: u32,
    pub received: u32,
    pub min_ms: Option<f64>,
    pub max_ms: Option<f64>,
    pub avg_ms: Option<f64>,
}

pub struct Ping;

impl Ping {
    pub fn new() -> Self {
        Self
    }

    pub fn ping(&self, host: &str, port: u16, count: u32) -> PingResponse {
        let mut latencies = Vec::new();
        let mut errors = 0;

        for _ in 0..count {
            let start = std::time::Instant::now();
            let addr = format!("{}:{}", host, port);
            match std::net::TcpStream::connect_timeout(
                &addr.parse().unwrap(),
                std::time::Duration::from_secs(1),
            ) {
                Ok(sock) => {
                    let elapsed = start.elapsed();
                    latencies.push(elapsed.as_secs_f64() * 1000.0);
                    drop(sock);
                }
                Err(_) => {
                    errors += 1;
                }
            }
            std::thread::sleep(std::time::Duration::from_millis(10));
        }

        PingResponse {
            sent: count,
            received: count - errors,
            min_ms: latencies.iter().min_by(|a, b| a.partial_cmp(b).unwrap()).copied(),
            max_ms: latencies.iter().max_by(|a, b| a.partial_cmp(b).unwrap()).copied(),
            avg_ms: if latencies.is_empty() {
                None
            } else {
                Some(latencies.iter().sum::<f64>() / latencies.len() as f64)
            },
        }
    }
}