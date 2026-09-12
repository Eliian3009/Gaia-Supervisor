//! Bench offline : évaluation santé + statut Wi-Fi (pas de scan offensif).
//!
//! ```bash
//! cargo bench -p gaia-network --bench network_hot_path
//! ```

use criterion::{black_box, criterion_group, criterion_main, Criterion};
use gaia_network::evaluate_network_health;
use gaia_network::types::NetworkSnapshot;
use gaia_network::wifi_status;
use std::time::Duration;

fn snapshot_fixture() -> NetworkSnapshot {
    NetworkSnapshot {
        source: "bench".into(),
        collected_at: "2026-09-12T00:00:00Z".into(),
        is_simulated: true,
        ..NetworkSnapshot::default()
    }
}

fn bench_evaluate_health(c: &mut Criterion) {
    let snap = snapshot_fixture();
    c.bench_function("network_evaluate_health", |b| {
        b.iter(|| evaluate_network_health(black_box(&snap)))
    });
}

fn bench_wifi_status(c: &mut Criterion) {
    c.bench_function("network_wifi_status", |b| {
        b.iter(|| {
            let _ = wifi_status();
        })
    });
}

fn short_config() -> Criterion {
    Criterion::default()
        .warm_up_time(Duration::from_millis(200))
        .measurement_time(Duration::from_secs(1))
        .sample_size(40)
}

criterion_group! {
    name = benches;
    config = short_config();
    targets = bench_evaluate_health, bench_wifi_status
}
criterion_main!(benches);
