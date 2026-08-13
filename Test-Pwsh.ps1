try {
    $v = $PSVersionTable.PSVersion.ToString()
    Write-Host ("pwsh REELLEMENT present: " + $v)
} catch {
    Write-Host "pwsh NE MARCHE PAS: " + $_.Exception.Message
}
