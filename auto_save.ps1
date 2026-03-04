$env:PATH += ";C:\Program Files\Git\bin"

$projectRoot = "c:\Users\HP\ecomart"
$debounceSeconds = 5   # Wait 5 seconds of no activity before committing

Write-Host "[AutoSave] Watching $projectRoot for changes..." -ForegroundColor Cyan

$watcher = New-Object System.IO.FileSystemWatcher
$watcher.Path = $projectRoot
$watcher.IncludeSubdirectories = $true
$watcher.EnableRaisingEvents = $true
$watcher.NotifyFilter = [System.IO.NotifyFilters]::LastWrite -bor [System.IO.NotifyFilters]::FileName

# Paths to ignore
$ignorePaths = @('\.git', 'node_modules', 'venv', '__pycache__', 'static[\\/]uploads', '\.pyc$')

$timer = $null
$lastChange = [DateTime]::MinValue

$action = {
    $path = $Event.SourceEventArgs.FullPath
    foreach ($ignore in $ignorePaths) {
        if ($path -match $ignore) { return }
    }

    $global:lastChange = [DateTime]::Now
    Write-Host "[AutoSave] Change detected: $path" -ForegroundColor Yellow
}

Register-ObjectEvent $watcher Changed -Action $action | Out-Null
Register-ObjectEvent $watcher Created -Action $action | Out-Null
Register-ObjectEvent $watcher Deleted -Action $action | Out-Null
Register-ObjectEvent $watcher Renamed -Action $action | Out-Null

$lastCommit = [DateTime]::MinValue

while ($true) {
    Start-Sleep -Seconds 1
    
    if ($global:lastChange -gt $lastCommit) {
        $secondsSinceChange = ([DateTime]::Now - $global:lastChange).TotalSeconds
        if ($secondsSinceChange -ge $debounceSeconds) {
            $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm"
            $result = git -C $projectRoot add . 2>&1
            $commitResult = git -C $projectRoot commit -m "auto-save: $timestamp" 2>&1
            
            if ($commitResult -match "nothing to commit") {
                # Nothing changed
            } elseif ($commitResult -match "master|main") {
                Write-Host "[AutoSave] ✅ Committed at $timestamp" -ForegroundColor Green
            } else {
                Write-Host "[AutoSave] $commitResult" -ForegroundColor Red
            }
            
            $lastCommit = [DateTime]::Now
        }
    }
}
