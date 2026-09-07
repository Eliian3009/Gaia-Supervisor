pub use foundation_db::FoundationDb;
pub use transactions::TransactionManager;

pub fn init_db() -> FoundationDb {
    FoundationDb::new()
}