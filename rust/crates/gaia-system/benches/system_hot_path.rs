//! Bench offline : télémétrie sysinfo (lecture locale).
//!
//! ```bash
//! cargo bench -p gaia-system --bench system_hot_path
//! ```

use criterion::{black_box, criterion_group, criterion_main, Criterion};
use gaia_system::collector::SysinfoCollector;
use gaia_system::service::SystemService;
use gaia_system::telemetry_json;
use std::time::Duration;

fn bench_telemetry(c: &mut Criterion) {
    let svc = SystemService::new(Box::new(
        SysinfoCollector::new().with_source("bench-sysinfo"),
    ));
    c.bench_function("system_get_telemetry", |b| {
        b.iter(|| {
            let summary = svc.get_telemetry().expect("telemetry");
            black_box(summary)
        })
    });
}

fn bench_telemetry_json(c: &mut Criterion) {
    let svc = SystemService::new(Box::new(
        SysinfoCollector::new().with_source("bench-sysinfo"),
    ));
    let summary = svc.get_telemetry().expect("telemetry");
    c.bench_function("system_telemetry_json", |b| {
        b.iter(|| telemetry_json(black_box(&summary)))
    });
}

fn short_config() -> Criterion {
    Criterion::default()
        .warm_up_time(Duration::from_millis(200))
        .measurement_time(Duration::from_secs(1))
        .sample_size(30)
}

criterion_group! {
    name = benches;
    config = short_config();
    targets = bench_telemetry, bench_telemetry_json
}
criterion_main!(benches);
