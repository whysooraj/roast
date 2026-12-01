use std::sync::{Arc, Mutex};
use std::collections::HashMap;

pub async fn get_or_fetch(cache: Arc<Mutex<HashMap<String, String>>>, key: String) -> String {
    let mut map = cache.lock().unwrap();
    if let Some(v) = map.get(&key) {
        return v.clone();
    }
    let fetched = fetch_remote(&key).await;
    map.insert(key, fetched.clone());
    fetched
}

pub fn batch_offset(page: u32, size: u32) -> u32 {
    page * size
}

async fn fetch_remote(_k: &str) -> String { String::new() }
