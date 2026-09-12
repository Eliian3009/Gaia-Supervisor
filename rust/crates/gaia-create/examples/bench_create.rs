//! Rapport JSON-ish : create stub (dream_seed) — pas de génération d'image.
//!
//! ```bash
//! cargo run -p gaia-create --example bench_create --release
//! ```

use gaia_create::{dream_seed, dream_seed_json};
use std::time::Instant;

fn measure(name: &str, iters: u32, mut f: impl FnMut()) {
    let t0 = Instant::now();
    f();
    let cold_ms = t0.elapsed().as_secs_f64() * 1000.0;
    for _ in 0..10 {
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
    println!("# gaia-create bench_create (offline-safe, stub local)");
    measure("create_stub_dream_seed", 400, || {
        let _ = dream_seed("cuivre patiné");
    });
    measure("create_stub_dream_json", 400, || {
        let _ = dream_seed_json("cuivre patiné");
    });
}
