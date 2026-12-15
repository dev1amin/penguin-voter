# [RK47] Penguin Vote Watchdog
# Mantem fill_penguin_form.py SEMPRE vivo, independente do vscode.
# Se o bot cair, religa em ate ~20s. Roda ate a tarefa agendada ser parada.

$ErrorActionPreference = 'SilentlyContinue'
$proj   = 'C:\Users\Equipe Lions\Documents\penguin-trade'
$python = 'C:\Users\Equipe Lions\AppData\Local\Programs\Python\Python311\python.exe'
$script = 'fill_penguin_form.py'
$wlog   = Join-Path $proj 'penguin_watchdog.log'
$outlog = Join-Path $proj 'penguin_watchdog_out.log'

function Write-WLog($msg) {
    $ts = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    Add-Content -Path $wlog -Value "$ts [WATCHDOG] $msg" -Encoding utf8
}

function Test-BotRunning {
    $procs = Get-CimInstance Win32_Process -Filter "Name='python.exe'"
    foreach ($p in $procs) {
        if ($p.CommandLine -and $p.CommandLine -match 'fill_penguin_form\.py') { return $true }
    }
    return $false
}

Write-WLog "watchdog iniciado (pid $PID)"

# Roda ate o fim do dia 17/12/2026. Depois disso para tudo e se remove.
$stopAfter = Get-Date '2026-12-18 00:00:00'
$startupEntry = Join-Path ([System.Environment]::GetFolderPath('Startup')) 'PenguinVoteWatchdog.vbs'

while ($true) {
    if ((Get-Date) -ge $stopAfter) {
        Write-WLog "passou do dia 17 -> parando bot e removendo autostart"
        Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'fill_penguin_form\.py' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
        Remove-Item $startupEntry -Force -ErrorAction SilentlyContinue
        Write-WLog "watchdog encerrado (fim do periodo)"
        break
    }
    if (-not (Test-BotRunning)) {
        Write-WLog "bot nao esta rodando -> religando"
        Start-Process -FilePath $python `
            -ArgumentList '-u', $script `
            -WorkingDirectory $proj `
            -WindowStyle Hidden `
            -RedirectStandardOutput $outlog `
            -RedirectStandardError  "$outlog.err"
        Start-Sleep -Seconds 10
        if (Test-BotRunning) { Write-WLog "bot subiu ok" }
        else { Write-WLog "AVISO: bot nao subiu, tento de novo no proximo ciclo" }
    }
    Start-Sleep -Seconds 20
}
