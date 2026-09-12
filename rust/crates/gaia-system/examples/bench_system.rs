//! Télémétrie sysinfo : cold / steady / débit.
//!
//! ```bash
//! cargo run -p gaia-system --example bench_system --release
//! ```

use gaia_system::collector::SysinfoCollector;
use gaia_system::service::SystemService;
use gaia_system::telemetry_json;
use std::time::Instant;

fn measure(name: &str, iters: u32, mut f: impl FnMut()) {
    let t0 = Instant::now();
    f();
    let cold_ms = t0.elapsed().as_secs_f64() * 1000.0;
    for _ in 0..3 {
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
    let svc = SystemService::new(Box::new(
        SysinfoCollector::new().with_source("bench-sysinfo"),
    ));
    println!("# gaia-system bench_system (offline-safe, lecture locale)");
    measure("system_telemetry", 40, || {
        let _ = svc.get_telemetry();
    });
    let summary = svc.get_telemetry().expect("telemetry");
    measure("system_telemetry_json", 400, || {
        let _ = telemetry_json(&summary);
    });
}
