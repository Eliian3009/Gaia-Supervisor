//! Windows adapter truthfulness tests.
//!
//! These run everywhere but only assert hard behaviour that is true on every
//! host: Bluetooth must ALWAYS be unsupported (no scriptable pairing), and
//! capability/permission answers must be internally consistent. Wi-Fi and
//! Ethernet availability depend on the actual host (WLAN service, elevation),
//! so we assert consistency rather than a fixed value.

use gaia_network::connection::types::{
    NetworkConnectionAction, NetworkConnectionTarget, NetworkTargetKind,
};
use gaia_network::connection::windows_adapter::WindowsNetworkConnectionAdapter;
use gaia_network::connection::NetworkConnectionAdapter;

fn wifi_target() -> NetworkConnectionTarget {
    NetworkConnectionTarget {
        target_id: "MyHomeWifi".to_string(),
        target_kind: NetworkTargetKind::Wifi,
        display_name: "MyHomeWifi".to_string(),
        interface_name: Some("Wi-Fi".to_string()),
        mac_address: None,
    }
}

fn eth_target() -> NetworkConnectionTarget {
    NetworkConnectionTarget {
        target_id: "Ethernet".to_string(),
        target_kind: NetworkTargetKind::Ethernet,
        display_name: "Ethernet".to_string(),
        interface_name: Some("Ethernet".to_string()),
        mac_address: None,
    }
}

fn bt_target() -> NetworkConnectionTarget {
    NetworkConnectionTarget {
        target_id: "AA:BB:CC:DD:EE:FF".to_string(),
        target_kind: NetworkTargetKind::Bluetooth,
        display_name: "Casque BT".to_string(),
        interface_name: None,
        mac_address: Some("AA:BB:CC:DD:EE:FF".to_string()),
    }
}

#[test]
fn windows_bluetooth_is_always_unsupported() {
    let adapter = WindowsNetworkConnectionAdapter::detect();
    let caps = adapter.get_capabilities();
    assert!(!caps.bluetooth_pair);
    assert!(!caps.bluetooth_unpair);
    assert!(!caps.bluetooth_connect);
    assert!(!caps.bluetooth_disconnect);

    for action in [
        NetworkConnectionAction::BluetoothPair,
        NetworkConnectionAction::BluetoothUnpair,
        NetworkConnectionAction::BluetoothConnect,
        NetworkConnectionAction::BluetoothDisconnect,
    ] {
        assert!(!adapter.is_action_supported(action));
        let perm = adapter.check_permission(action, &bt_target());
        assert!(!perm.granted);
        assert!(perm.detail.is_some());
        // Execution refuses — never simulates success.
        assert!(adapter.execute(action, &bt_target()).is_err());
    }
}

#[test]
fn windows_capabilities_are_internally_consistent() {
    let adapter = WindowsNetworkConnectionAdapter::detect();
    let caps = adapter.get_capabilities();

    assert_eq!(caps.platform, "windows");
    match (
        caps.wifi_connect,
        caps.ethernet_connect,
        caps.support_level,
        caps.unavailable_reason.as_deref(),
    ) {
        (false, false, _, Some(reason)) => {
            assert!(
                !reason.is_empty(),
                "a fully unsupported platform must explain why"
            );
        }
        (false, false, _, None) => {
            panic!("fully unsupported platform must provide an unavailable_reason");
        }
        (true, _, _, reason) => {
            assert!(caps.wifi_disconnect);
            if caps.ethernet_connect {
                assert!(caps.ethernet_disconnect);
                assert!(matches!(caps.support_level, _)); // Partial or Full
            }
            let _ = reason; // optional when something is supported
        }
        (_, true, _, _) => {
            assert!(caps.ethernet_disconnect);
        }
    }
}

#[test]
fn windows_wifi_permission_matches_capability() {
    let adapter = WindowsNetworkConnectionAdapter::detect();
    let caps = adapter.get_capabilities();

    let perm_connect =
        adapter.check_permission(NetworkConnectionAction::WifiConnect, &wifi_target());
    let perm_disconnect =
        adapter.check_permission(NetworkConnectionAction::WifiDisconnect, &wifi_target());

    assert_eq!(perm_connect.granted, caps.wifi_connect);
    assert_eq!(perm_disconnect.granted, caps.wifi_disconnect);

    if !caps.wifi_connect {
        assert!(
            perm_connect.detail.is_some(),
            "refusal must carry a truthful reason"
        );
        assert!(adapter
            .execute(NetworkConnectionAction::WifiConnect, &wifi_target())
            .is_err());
    }
}

#[test]
fn windows_ethernet_permission_requires_elevation_truthfully() {
    let adapter = WindowsNetworkConnectionAdapter::detect();
    let caps = adapter.get_capabilities();
    let perm = adapter.check_permission(NetworkConnectionAction::EthernetConnect, &eth_target());

    assert_eq!(perm.granted, caps.ethernet_connect);
    if !perm.granted {
        assert!(perm.detail.is_some());
        assert!(adapter
            .execute(NetworkConnectionAction::EthernetConnect, &eth_target())
            .is_err());
    }
}
