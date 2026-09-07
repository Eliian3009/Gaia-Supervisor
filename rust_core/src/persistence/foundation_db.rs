use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::sync::Mutex;

#[derive(Debug, Serialize, Deserialize)]
pub struct Transaction {
    pub operations: Vec<Operation>,
    pub status: String,
}

#[derive(Debug, Serialize, Deserialize)]
pub struct Operation {
    pub op: String,
    pub key: String,
    pub status: String,
}

pub struct FoundationDb {
    data: Mutex<HashMap<String, Vec<u8>>>,
}

impl FoundationDb {
    pub fn new() -> Self {
        Self {
            data: Mutex::new(HashMap::new()),
        }
    }

    pub fn get(&self, key: &str) -> Option<Vec<u8>> {
        self.data.lock().unwrap().get(key).cloned()
    }

    pub fn set(&self, key: &str, value: Vec<u8>) {
        self.data.lock().unwrap().insert(key.to_string(), value);
    }

    pub fn delete(&self, key: &str) {
        self.data.lock().unwrap().remove(key);
    }

    pub fn transaction(&self, operations: Vec<(String, String, Option<Vec<u8>>)>) -> Transaction {
        let mut txn = Transaction {
            operations: Vec::new(),
            status: "pending".to_string(),
        };

        for (op, key, value) in operations {
            match op.as_str() {
                "set" => {
                    if let Some(v) = value {
                        self.set(&key, v);
                        txn.operations.push(Operation {
                            op: op,
                            key: key,
                            status: "ok".to_string(),
                        });
                    }
                }
                "delete" => {
                    self.delete(&key);
                    txn.operations.push(Operation {
                        op: op,
                        key: key,
                        status: "ok".to_string(),
                    });
                }
                _ => {
                    txn.status = "aborted".to_string();
                    return txn;
                }
            }
        }

        txn.status = "committed".to_string();
        txn
    }
}