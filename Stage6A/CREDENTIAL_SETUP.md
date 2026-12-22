# Local credentials

No key is needed for verification, replay or simulation. The console reads OPENROUTER_API_KEY from the process first, then Stage6A/.env if absent. Copy .env.example to .env and fill in the single assignment locally. Keep keys out of chat, source, command arguments, screenshots and persistent shell profiles.

For a future authorized local presence check only, open a private PowerShell session at the repository root with no existing key or transcription. Use this hidden prompt.

```powershell
$secure = Read-Host 'OpenRouter key' -AsSecureString
try {
    $env:OPENROUTER_API_KEY = [System.Net.NetworkCredential]::new('', $secure).Password
    python -B Stage6A/console.py check
} finally {
    Remove-Item Env:OPENROUTER_API_KEY -ErrorAction SilentlyContinue
    $secure.Dispose()
}
```

The check tests printable syntax and length only. It cannot establish validity or credit. The CLI consumes the variable before launching child processes. Only the wire builds the authorization header. Do not run other commands with the variable set. Process memory and privileged host inspection remain outside application isolation. Use a separate restricted key with a spending limit for future approved work. Revoke it if exposed.

Git ignores root and Stage6A local environment variants. Never force-add them. The integration inventory uses an explicit file list.
