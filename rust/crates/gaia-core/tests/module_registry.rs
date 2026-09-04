use gaia_core::modules::{ModuleId, ModuleRegistry};

#[test]
fn test_default_registry_contains_core_and_productivity_modules() {
    let registry = ModuleRegistry::default();
    let modules = registry.list();

    assert_eq!(modules.len(), 9, "Registry must contain Hub, Chat, Notes, Contacts, Agenda, System, Sante, Reseau, Connexion");

    let hub = registry
        .get(&ModuleId::Hub)
        .expect("Hub module must be registered");
    assert_eq!(hub.id, ModuleId::Hub);
    assert_eq!(hub.name, "Hub");
    assert_eq!(hub.route, "hub");
    assert!(hub.enabled);

    let chat = registry
        .get(&ModuleId::Chat)
        .expect("Chat module must be registered");
    assert_eq!(chat.id, ModuleId::Chat);
    assert_eq!(chat.name, "Chat");
    assert_eq!(chat.route, "chat");
    assert!(chat.enabled);

    let notes = registry
        .get(&ModuleId::Notes)
        .expect("Notes module must be registered");
    assert_eq!(notes.id, ModuleId::Notes);
    assert_eq!(notes.name, "Notes");
    assert_eq!(notes.route, "notes");
    assert!(notes.enabled);

    let contacts = registry
        .get(&ModuleId::Contacts)
        .expect("Contacts module must be registered");
    assert_eq!(contacts.id, ModuleId::Contacts);
    assert_eq!(contacts.name, "Contacts");
    assert_eq!(contacts.route, "contacts");
    assert!(contacts.enabled);

    let agenda = registry
        .get(&ModuleId::Agenda)
        .expect("Agenda module must be registered");
    assert_eq!(agenda.id, ModuleId::Agenda);
    assert_eq!(agenda.name, "Agenda");
    assert_eq!(agenda.route, "agenda");
    assert!(agenda.enabled);

    let system = registry
        .get(&ModuleId::System)
        .expect("System module must be registered");
    assert_eq!(system.id, ModuleId::System);
    assert_eq!(system.name, "System");
    assert_eq!(system.route, "system");
    assert!(system.enabled);

    let sante = registry
        .get(&ModuleId::Sante)
        .expect("Sante module must be registered");
    assert_eq!(sante.id, ModuleId::Sante);
    assert_eq!(sante.name, "Santé");
    assert_eq!(sante.route, "sante");
    assert!(sante.enabled);

    let reseau = registry
        .get(&ModuleId::Reseau)
        .expect("Reseau module must be registered");
    assert_eq!(reseau.id, ModuleId::Reseau);
    assert_eq!(reseau.name, "Réseau");
    assert_eq!(reseau.route, "reseau");
    assert!(reseau.enabled);

    let connexion = registry
        .get(&ModuleId::Connexion)
        .expect("Connexion module must be registered");
    assert_eq!(connexion.id, ModuleId::Connexion);
    assert_eq!(connexion.name, "Connexion");
    assert_eq!(connexion.route, "connexion");
    assert!(connexion.enabled);
}

#[test]
fn test_registry_lookup_by_string_slug() {
    let registry = ModuleRegistry::default();

    assert!(registry.get_by_slug("hub").is_some());
    assert!(registry.get_by_slug("chat").is_some());
    assert!(registry.get_by_slug("notes").is_some());
    assert!(registry.get_by_slug("contacts").is_some());
    assert!(registry.get_by_slug("agenda").is_some());
    assert!(registry.get_by_slug("system").is_some());
    assert!(registry.get_by_slug("sante").is_some());
    assert!(registry.get_by_slug("reseau").is_some());
    assert!(registry.get_by_slug("connexion").is_some());
    assert!(registry.get_by_slug("python_arbitrary_tools").is_none());
    assert!(registry.get_by_slug("arbitrary_execution").is_none());
}

#[test]
fn test_registry_rejects_unauthorized_runtime_modules() {
    let registry = ModuleRegistry::default();
    assert!(registry.is_enabled("hub"));
    assert!(registry.is_enabled("chat"));
    assert!(registry.is_enabled("notes"));
    assert!(registry.is_enabled("contacts"));
    assert!(registry.is_enabled("agenda"));
    assert!(registry.is_enabled("system"));
    assert!(registry.is_enabled("sante"));
    assert!(registry.is_enabled("reseau"));
    assert!(registry.is_enabled("connexion"));
    assert!(!registry.is_enabled("shell_exec"));
    assert!(!registry.is_enabled("python_port"));
}
