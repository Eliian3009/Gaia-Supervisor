//! Bench offline : dream_seed / JSON FFI (pas d'appel ComfyUI).
//!
//! ```bash
//! cargo bench -p gaia-create --bench create_hot_path
//! ```

use criterion::{black_box, criterion_group, criterion_main, Criterion};
use gaia_create::{dream_seed, dream_seed_json};
use std::time::Duration;

fn bench_dream_seed(c: &mut Criterion) {
    c.bench_function("create_dream_seed", |b| {
        b.iter(|| dream_seed(black_box("cuivre patiné, brume lente")))
    });
}

fn bench_dream_seed_json(c: &mut Criterion) {
    c.bench_function("create_dream_seed_json", |b| {
        b.iter(|| dream_seed_json(black_box("cuivre patiné")))
    });
}

fn short_config() -> Criterion {
    Criterion::default()
        .warm_up_time(Duration::from_millis(200))
        .measurement_time(Duration::from_secs(1))
        .sample_size(50)
}

criterion_group! {
    name = benches;
    config = short_config();
    targets = bench_dream_seed, bench_dream_seed_json
}
criterion_main!(benches);
