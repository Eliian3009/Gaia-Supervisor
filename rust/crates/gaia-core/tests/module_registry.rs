use gaia_core::modules::{ModuleId, ModuleRegistry};

#[test]
fn test_default_registry_contains_hub_and_chat_only() {
    let registry = ModuleRegistry::default();
    let modules = registry.list();

    assert_eq!(modules.len(), 2, "First slice must register exactly Hub and Chat");
    
    let hub = registry.get(&ModuleId::Hub).expect("Hub module must be registered");
    assert_eq!(hub.id, ModuleId::Hub);
    assert_eq!(hub.name, "Hub");
    assert_eq!(hub.route, "hub");
    assert!(hub.enabled);

    let chat = registry.get(&ModuleId::Chat).expect("Chat module must be registered");
    assert_eq!(chat.id, ModuleId::Chat);
    assert_eq!(chat.name, "Chat");
    assert_eq!(chat.route, "chat");
    assert!(chat.enabled);
}

#[test]
fn test_registry_lookup_by_string_slug() {
    let registry = ModuleRegistry::default();
    
    assert!(registry.get_by_slug("hub").is_some());
    assert!(registry.get_by_slug("chat").is_some());
    assert!(registry.get_by_slug("python_arbitrary_tools").is_none());
    assert!(registry.get_by_slug("arbitrary_execution").is_none());
}

#[test]
fn test_registry_rejects_unauthorized_runtime_modules() {
    let registry = ModuleRegistry::default();
    assert!(registry.is_enabled("hub"));
    assert!(registry.is_enabled("chat"));
    assert!(!registry.is_enabled("shell_exec"));
    assert!(!registry.is_enabled("python_port"));
}
