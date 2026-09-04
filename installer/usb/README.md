# Support USB Ventoy Gaia

## Structure cible

```text
GAIA-BOOT/
├── ISO/
│   ├── Windows-11.iso
│   └── Nobara.iso
├── TryOmarchy/
│   ├── TryOmarchy.exe
│   ├── rootfs.ext4.zst
│   ├── vmlinuz-linux
│   ├── initramfs-linux.img
│   └── SHA256SUMS
├── Gaia/
│   ├── Install-Gaia.bat
│   ├── installer/
│   └── config/
└── ventoy-manifest.json
```

Windows et Nobara apparaissent dans le menu Ventoy. Try Omarchy est lancé depuis
Windows avec ses artefacts officiels ; aucun fichier `omarchy.iso` n’est attendu.

Les champs SHA-256 absents pour Windows et Nobara doivent être complétés après le
choix exact de leur version. Ne jamais utiliser une empreinte correspondant à une
autre version.
