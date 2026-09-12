//! Bench offline : index + recherche FTS sur un mini dossier.
//!
//! ```bash
//! cargo bench -p gaia-knowledge --bench knowledge_hot_path
//! ```

use criterion::{black_box, criterion_group, criterion_main, Criterion};
use gaia_knowledge::search_path;
use std::time::Duration;

fn tiny_workspace() -> tempfile::TempDir {
    let tmp = tempfile::tempdir().expect("tempdir");
    std::fs::write(
        tmp.path().join("note.md"),
        "Gaia knowledge copper console offline Trust=0.\n",
    )
    .expect("write");
    tmp
}

fn bench_search_path(c: &mut Criterion) {
    let tmp = tiny_workspace();
    let root = tmp.path().to_str().expect("utf8").to_string();
    c.bench_function("knowledge_search_path", |b| {
        b.iter(|| search_path(black_box(&root), black_box("copper console")))
    });
}

fn short_config() -> Criterion {
    Criterion::default()
        .warm_up_time(Duration::from_millis(200))
        .measurement_time(Duration::from_secs(1))
        .sample_size(20)
}

criterion_group! {
    name = benches;
    config = short_config();
    targets = bench_search_path
}
criterion_main!(benches);
