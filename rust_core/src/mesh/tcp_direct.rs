//! TCP Direct connection for RJ45 direct link.
use std::net::TcpStream;
use std::time::{Duration, Instant};

pub struct TcpDirect {
    host: String,
    port: u16,
}

impl TcpDirect {
    pub fn new(host: &str, port: u16) -> Self {
        Self { host: host.to_string(), port }
    }

    pub fn connect(&self) -> Result<TcpStream, String> {
        let addr = format!("{}:{}", self.host, self.port);
        TcpStream::connect(&addr).map_err(|e| e.to_string())
    }

    pub fn ping(&self, count: u32) -> PingResult {
        let mut latencies = Vec::new();
        let mut errors = 0;

        for _ in 0..count {
            let start = Instant::now();
            match self.connect() {
                Ok(mut stream) => {
                    let elapsed = start.elapsed();
                    latencies.push(elapsed);
                    drop(stream);
                }
                Err(_) => {
                    errors += 1;
                }
            }
            std::thread::sleep(Duration::from_millis(10));
        }

        PingResult {
            sent: count,
            received: count - errors,
            latencies,
        }
    }
}

pub struct PingResult {
    pub sent: u32,
    pub received: u32,
    pub latencies: Vec<Duration>,
}

impl PingResult {
    pub fn min_ms(&self) -> Option<f64> {
        self.latencies.iter().map(|d| d.as_secs_f64() * 1000.0).min_by(|a, b| a.partial_cmp(b).unwrap())
    }

    pub fn max_ms(&self) -> Option<f64> {
        self.latencies.iter().map(|d| d.as_secs_f64() * 1000.0).max_by(|a, b| a.partial_cmp(b).unwrap())
    }

    pub fn avg_ms(&self) -> Option<f64> {
        if self.latencies.is_empty() {
            None
        } else {
            Some(self.latencies.iter().map(|d| d.as_secs_f64() * 1000.0).sum::<f64>() / self.latencies.len() as f64)
        }
    }
}