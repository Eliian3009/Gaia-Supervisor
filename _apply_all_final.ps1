<# _apply_all_final.ps1 - Setup complet Mini-PC (idempotent), 1 seul clic UAC.
   - Partage SMB Gaia (C:\Gaia) : creation sans grant, puis droits NTFS via icacls SID
   - WinRM + TrustedHosts 10.0.0.1 + AllowUnencrypted
   - Compte Invite actif (connexion workgroup)
   - Firewall partage + WinRM
   - Loggue dans _apply_all_final.log
#>
$ErrorActionPreference = 'Stop'
$log = Join-Path $PSScriptRoot '_apply_all_final.log'
Start-Transcript -Path $log -Force | Out-Null
$PuissanceIP = '10.0.0.1'
$SharePath   = 'C:\Gaia'
$ShareName   = 'Gaia'
$SID         = 'S-1-1-0'   # Everyone (langue-indépendant)

function W  { param($m) Write-Host $m -ForegroundColor Cyan }
function Ok { param($m) Write-Host "   [OK] $m" -ForegroundColor Green }
function Er { param($m) Write-Host "   [ERREUR] $m" -ForegroundColor Red }
function Wn { param($m) Write-Host "   [WARN] $m" -ForegroundColor Yellow }

if (-not (([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator))) {
    Er 'Non administrateur (lance en tant qu administrateur).'; Stop-Transcript; exit 1
}
Ok 'Droits administrateur confirmes'
W "=== SETUP MINI-PC COMPLET (10.0.0.2) ==="

# ---------- 1) PARTAGE SMB ----------
W "1/3 PARTAGE SMB $ShareName ($SharePath)"
try {
    if (-not (Test-Path $SharePath)) { New-Item -ItemType Directory -Path $SharePath -Force | Out-Null; Ok "Dossier cree" } else { Ok "Dossier existe" }
    $old = Get-SmbShare -Name $ShareName -ErrorAction SilentlyContinue
    if ($old) { $old | Remove-SmbShare -Force -ErrorAction Stop; Ok "Ancien partage supprime" }

    # Creation du partage SANS -FullAccess (evite l'erreur de resolution SID dans New-SmbShare)
    try {
        New-SmbShare -Name $ShareName -Path $SharePath -ErrorAction Stop | Out-Null
        Ok "Partage $ShareName cree (sans grant)"
    } catch {
        Er "New-SmbShare echoue: $($_.Exception.Message)"
    }

    # Droits NTFS via icacls en appelant cmd (bypass du parser PS), SID *S-1-1-0 directement
    try {
        cmd /c "icacls `"$SharePath`" /grant `"*S-1-1-0:(OI)(CI)F`"" 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) { Ok "Droits NTFS Everyone (F) poses via icacls (cmd)" }
        else { Wn "icacls SID failed (exit=$LASTEXITCODE), retry nom FR" }
    } catch { Wn "icacls: $($_.Exception.Message)" }

    # Fallback nom local FR si icacls a echoue
    if (-not (Get-SmbShare -Name $ShareName -ErrorAction SilentlyContinue)) {
        try {
            cmd /c "icacls `"$SharePath`" /grant `"*Tout le monde:(OI)(CI)F`"" 2>&1 | Out-Null
            if ($LASTEXITCODE -eq 0) { Ok "Droits NTFS poses (Tout le monde)" } else { Er "icacls FR failed" }
        } catch { Er "icacls FR: $($_.Exception.Message)" }
    }

    Enable-NetFirewallRule -DisplayGroup "File and Printer Sharing" -ErrorAction SilentlyContinue
    Ok "Firewall partage fichiers active"
    if (Test-Path ("\\" + $env:COMPUTERNAME + "\" + $ShareName)) { Ok "Test local OK" } else { Wn "Test local echoue" }
} catch { Er "Partage SMB bloc fatal: $($_.Exception.Message)" }

# ---------- 2) WINRM ----------
W "2/3 WINRM + TrustedHosts $PuissanceIP"
try {
    Set-Service -Name WinRM -StartupType Automatic -ErrorAction Stop
    Start-Service -Name WinRM -ErrorAction Stop; Ok "WinRM demarre (auto)"
    $o = winrm quickconfig -quiet -force 2>&1
    if ($LASTEXITCODE -eq 0) { Ok "winrm quickconfig OK" } else { Wn "quickconfig: $o" }
    Set-Item WSMan:\localhost\Client\TrustedHosts -Value $PuissanceIP -Force -ErrorAction Stop; Ok "TrustedHosts = $PuissanceIP"
    Set-Item WSMan:\localhost\Service\AllowUnencrypted -Value $true -Force -ErrorAction Stop; Ok "AllowUnencrypted = true"
    Enable-NetFirewallRule -DisplayGroup "Windows Remote Management" -ErrorAction SilentlyContinue; Ok "Firewall WinRM active"
} catch { Er "WinRM: $($_.Exception.Message)" }

# ---------- 3) COMPTE INVITE ----------
W "3/3 Compte Invite (connexion workgroup anonyme)"
try {
    $g = Get-LocalUser -Name 'guest' -ErrorAction SilentlyContinue
    if ($g) { $g | Set-LocalUser -Enabled $true -ErrorAction Stop; Ok "Compte local 'guest' active" }
    else {
        # fallback SID: le compte système 501 = guest
        cmd /c "net user guest /active:yes" 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) { Ok "Guest active via net user" } else { Wn "Guest introuvable/inaactif (SMB use creds instead)" }
    }
} catch { Wn "Guest: $($_.Exception.Message)" }

# ---------- RESUME ----------
W "`n=== RESUME ==="
$sh = Get-SmbShare -Name $ShareName -ErrorAction SilentlyContinue
if ($sh) { Ok "Partage SMB: \\$env:COMPUTERNAME\$ShareName -> $($sh.Path)" } else { Er "Partage SMB: ABSENT" }
$svc = Get-Service WinRM -ErrorAction SilentlyContinue
if ($svc -and $svc.Status -eq 'Running') { Ok "WinRM: RUNNING" } else { Er "WinRM: ARRETE" }
try { $th = Get-Item WSMan:\localhost\Client\TrustedHosts -ErrorAction Stop; Ok "TrustedHosts: $($th.Value)" } catch { Er "TrustedHosts: ??" }

W "`n=== DEPUIS PUISSANCE (10.0.0.1) ===`n  net use Z: \\10.0.0.2\Gaia`n  Enter-PSSession -ComputerName 10.0.0.2 -Credential (Get-Credential)"
W "`n=== FIN ==="
Stop-Transcript
