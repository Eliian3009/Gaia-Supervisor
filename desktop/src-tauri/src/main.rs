fn main() {
    let builder = tauri::Builder::default();
    gaia_desktop::create_app(builder)
        .run(tauri::generate_context!())
        .expect("error while running gaia-os tauri application");
}
