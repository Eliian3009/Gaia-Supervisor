//! Rapport JSON : cold start / steady-state / débit (offline-safe).
//!
//! ```bash
//! cargo run -p gaia-network --example bench_network --release
//! ```

use gaia_network::evaluate_network_health;
use gaia_network::types::NetworkSnapshot;
use gaia_network::{wifi_scan, wifi_status};
use std::time::Instant;

fn measure(name: &str, iters: u32, mut f: impl FnMut()) {
    let t0 = Instant::now();
    f();
    let cold_ms = t0.elapsed().as_secs_f64() * 1000.0;
    for _ in 0..5 {
        f();
    }
    let mut samples = Vec::with_capacity(iters as usize);
    let window = Instant::now();
    for _ in 0..iters {
        let s = Instant::now();
        f();
        samples.push(s.elapsed().as_secs_f64() * 1000.0);
    }
    let elapsed = window.elapsed().as_secs_f64();
    samples.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let median = samples[samples.len() / 2];
    let ops = if elapsed > 0.0 {
        iters as f64 / elapsed
    } else {
        0.0
    };
    println!(
        "{name:<28} cold={cold_ms:8.3} ms  steady={median:8.3} ms  {ops:8.1} ops/s"
    );
}

fn main() {
    let snap = NetworkSnapshot {
        source: "bench".into(),
        collected_at: "2026-09-12T00:00:00Z".into(),
        is_simulated: true,
        ..NetworkSnapshot::default()
    };
    println!("# gaia-network bench_network (offline-safe, lecture seule)");
    measure("network_evaluate_health", 200, || {
        let _ = evaluate_network_health(&snap);
    });
    measure("network_status", 30, || {
        let _ = wifi_status();
    });
    measure("network_scan", 8, || {
        let _ = wifi_scan();
    });
}
