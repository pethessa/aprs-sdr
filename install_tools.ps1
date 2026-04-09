# Install Scoop and APRS Tools
# Run this script as Administrator in PowerShell

Write-Host "Installing Scoop package manager..." -ForegroundColor Green

# Install Scoop
if (!(Get-Command scoop -ErrorAction SilentlyContinue)) {
    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
    try {
        Invoke-WebRequest -Uri https://get.scoop.sh -OutFile scoop-installer.ps1 -UseBasicParsing
        & .\scoop-installer.ps1
        Remove-Item scoop-installer.ps1 -ErrorAction SilentlyContinue
    } catch {
        Write-Host "Failed to install Scoop. Please install manually from https://scoop.sh" -ForegroundColor Red
        exit 1
    }
}

# Refresh environment
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

# Add buckets
Write-Host "Adding scoop buckets..." -ForegroundColor Green
scoop bucket add main
scoop bucket add extras

# Install rtl-sdr tools
Write-Host "Installing rtl-sdr tools..." -ForegroundColor Green
try {
    scoop install rtl-sdr
} catch {
    Write-Host "Failed to install rtl-sdr via scoop. Installing manually..." -ForegroundColor Yellow

    # Manual rtl-sdr installation
    $rtlSdrUrl = "https://github.com/osmocom/rtl-sdr/releases/download/v2.0.1/rtl-sdr-2.0.1-win64.zip"
    $tempDir = "$env:TEMP\rtl-sdr-install"
    New-Item -ItemType Directory -Force -Path $tempDir | Out-Null
    Set-Location $tempDir

    try {
        Invoke-WebRequest -Uri $rtlSdrUrl -OutFile rtl-sdr.zip -UseBasicParsing
        Expand-Archive -Path rtl-sdr.zip -DestinationPath .

        $installPath = "$env:USERPROFILE\scoop\apps\rtl-sdr\current"
        New-Item -ItemType Directory -Force -Path $installPath | Out-Null
        Copy-Item "rtl-sdr-2.0.1-win64\*" -Destination $installPath -Recurse -Force

        # Add to PATH
        $currentPath = [Environment]::GetEnvironmentVariable("Path", "User")
        if ($currentPath -notlike "*$installPath*") {
            $newPath = "$currentPath;$installPath"
            [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
        }

        Write-Host "rtl-sdr installed manually!" -ForegroundColor Green
    } catch {
        Write-Host "Manual rtl-sdr installation failed. Please download from https://github.com/osmocom/rtl-sdr/releases" -ForegroundColor Red
    }

    Set-Location $env:USERPROFILE
    Remove-Item $tempDir -Recurse -Force -ErrorAction SilentlyContinue
}

# Install direwolf
Write-Host "Installing direwolf..." -ForegroundColor Green

# Create temp directory
$tempDir = "$env:TEMP\direwolf-install"
New-Item -ItemType Directory -Force -Path $tempDir | Out-Null
Set-Location $tempDir

# Try to get latest release info, fallback to known URL
$direwolfUrl = "https://github.com/wb2osz/direwolf/releases/download/1.7.0/direwolf-1.7.0-x86_64.zip"

try {
    Write-Host "Downloading direwolf..." -ForegroundColor Yellow
    $zipFile = "$tempDir\direwolf.zip"
    Invoke-WebRequest -Uri $direwolfUrl -OutFile $zipFile -UseBasicParsing
    Expand-Archive -Path $zipFile -DestinationPath $tempDir

    # Find the direwolf directory
    $direwolfDir = Get-ChildItem -Directory | Where-Object { $_.Name -like "direwolf*" } | Select-Object -First 1

    if (!$direwolfDir) {
        # Try to find any directory that might contain direwolf
        $direwolfDir = Get-ChildItem -Directory | Select-Object -First 1
    }

    if ($direwolfDir) {
        $installPath = "$env:USERPROFILE\scoop\apps\direwolf\current"
        New-Item -ItemType Directory -Force -Path $installPath | Out-Null

        # Copy files
        Copy-Item "$direwolfDir\*" -Destination $installPath -Recurse -Force

        # Add to PATH
        $currentPath = [Environment]::GetEnvironmentVariable("Path", "User")
        if ($currentPath -notlike "*$installPath*") {
            $newPath = "$currentPath;$installPath"
            [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
        }

        Write-Host "Direwolf installed successfully!" -ForegroundColor Green
    } else {
        Write-Host "Error: Could not find direwolf directory in extracted files" -ForegroundColor Red
        Write-Host "Extracted contents:" -ForegroundColor Yellow
        Get-ChildItem -Path $tempDir -Recurse | Format-Table Name, PSIsContainer
    }
} catch {
    Write-Host "Direwolf installation failed: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Please download manually from https://github.com/wb2osz/direwolf/releases" -ForegroundColor Yellow
}

# Cleanup
Set-Location $env:USERPROFILE
Remove-Item $tempDir -Recurse -Force -ErrorAction SilentlyContinue

# Refresh environment again
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

# Verify installation
Write-Host "`nVerifying installation..." -ForegroundColor Green

Write-Host "rtl_fm version:" -ForegroundColor Yellow
try {
    $rtlFmOutput = & rtl_fm --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ rtl_fm installed" -ForegroundColor Green
        if ($rtlFmOutput) { Write-Host "  $rtlFmOutput" }
    } else {
        throw "Command failed"
    }
} catch {
    Write-Host "✗ rtl_fm not found" -ForegroundColor Red
    Write-Host "  Make sure $env:USERPROFILE\scoop\apps\rtl-sdr\current is in PATH" -ForegroundColor Yellow
}

Write-Host "direwolf version:" -ForegroundColor Yellow
try {
    $dwOutput = & direwolf --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ direwolf installed" -ForegroundColor Green
        if ($dwOutput) { Write-Host "  $dwOutput" }
    } else {
        throw "Command failed"
    }
} catch {
    Write-Host "✗ direwolf not found" -ForegroundColor Red
    Write-Host "  Make sure $env:USERPROFILE\scoop\apps\direwolf\current is in PATH" -ForegroundColor Yellow
}

Write-Host "`nInstallation complete!" -ForegroundColor Green
Write-Host "You may need to restart PowerShell for PATH changes to take effect." -ForegroundColor Cyan
Write-Host "Run 'python aprs_receiver_cli.py' to start receiving APRS packets." -ForegroundColor Cyan

        # Copy files
        Copy-Item "$direwolfDir\*" -Destination $installPath -Recurse -Force

        # Add to PATH
        $currentPath = [Environment]::GetEnvironmentVariable("Path", "User")
        if ($currentPath -notlike "*$installPath*") {
            $newPath = "$currentPath;$installPath"
            [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
        }

        Write-Host "Direwolf installed successfully!" -ForegroundColor Green
    } else {
        Write-Host "Error: Could not find direwolf directory in extracted files" -ForegroundColor Red
    }
} else {
    Write-Host "Error: Could not find Windows x64 release for direwolf" -ForegroundColor Red
}

# Cleanup
Set-Location $env:USERPROFILE
Remove-Item $tempDir -Recurse -Force

# Verify installation
Write-Host "`nVerifying installation..." -ForegroundColor Green
Write-Host "rtl_fm version:" -ForegroundColor Yellow
rtl_fm --version 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ rtl_fm installed" -ForegroundColor Green
} else {
    Write-Host "✗ rtl_fm not found" -ForegroundColor Red
}

Write-Host "direwolf version:" -ForegroundColor Yellow
direwolf --version 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ direwolf installed" -ForegroundColor Green
} else {
    Write-Host "✗ direwolf not found" -ForegroundColor Red
}

Write-Host "`nInstallation complete!" -ForegroundColor Green
Write-Host "Run 'python aprs_receiver_cli.py' to start receiving APRS packets." -ForegroundColor Cyan