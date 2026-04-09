# Quick Spectrum Analysis Script
# Test APRS frequency spectrum with RTL-SDR

param(
    [switch]$UseRTLPower,
    [switch]$UseSDSharp,
    [int]$Duration = 30
)

Write-Host "APRS Spectrum Analysis Tool" -ForegroundColor Cyan
Write-Host "==========================" -ForegroundColor Cyan

# Check if RTL-SDR tools are available
$rtlTest = Get-Command rtl_test -ErrorAction SilentlyContinue
$rtlPower = Get-Command rtl_power -ErrorAction SilentlyContinue
$rtlFm = Get-Command rtl_fm -ErrorAction SilentlyContinue

if (-not $rtlTest) {
    Write-Host "ERROR: rtl_test not found. Please run install_tools.ps1 first." -ForegroundColor Red
    exit 1
}

# Test device detection
Write-Host "Testing RTL-SDR device detection..." -ForegroundColor Yellow
try {
    $testResult = & rtl_test -t 2>&1
    if ($testResult -match "No supported devices found") {
        Write-Host "ERROR: No RTL-SDR device detected!" -ForegroundColor Red
        Write-Host "Please install WinUSB driver with zadig.exe" -ForegroundColor Red
        Write-Host "See: https://github.com/pbatard/libwdi/wiki/Zadig" -ForegroundColor Yellow
        exit 1
    } else {
        Write-Host "SUCCESS: RTL-SDR device detected!" -ForegroundColor Green
    }
} catch {
    Write-Host "ERROR: Failed to run rtl_test" -ForegroundColor Red
    exit 1
}

if ($UseRTLPower) {
    Write-Host "`nRunning rtl_power spectrum scan..." -ForegroundColor Yellow
    Write-Host "Scanning 144.0 - 145.0 MHz for $Duration seconds..." -ForegroundColor Yellow

    $outputFile = "aprs_spectrum_$(Get-Date -Format 'yyyyMMdd_HHmmss').csv"

    try {
        & rtl_power -f 144.0M:145.0M:1k -g 40 -i 1 -e $Duration $outputFile

        if (Test-Path $outputFile) {
            Write-Host "Spectrum data saved to: $outputFile" -ForegroundColor Green
            Write-Host "You can open this CSV in Excel or plot with Python to visualize the spectrum." -ForegroundColor Green

            # Quick analysis of the CSV
            $lines = Get-Content $outputFile | Select-Object -Skip 1
            $maxPower = 0
            $aprsFreq = $null

            foreach ($line in $lines) {
                $parts = $line -split ','
                if ($parts.Count -ge 7) {
                    $freq = [double]$parts[2]
                    $power = [double]$parts[6]

                    if ($freq -ge 144.39 -and $freq -le 144.39) {
                        if ($power -gt $maxPower) {
                            $maxPower = $power
                            $aprsFreq = $freq
                        }
                    }
                }
            }

            Write-Host "`nAPRS Frequency Analysis:" -ForegroundColor Cyan
            Write-Host "Max power at APRS freq: $($maxPower.ToString('F2')) dB" -ForegroundColor White
            Write-Host "Frequency: $($aprsFreq) MHz" -ForegroundColor White

            if ($maxPower -gt -50) {
                Write-Host "GOOD: Strong signal detected at APRS frequency!" -ForegroundColor Green
            } elseif ($maxPower -gt -80) {
                Write-Host "FAIR: Weak signal detected at APRS frequency." -ForegroundColor Yellow
            } else {
                Write-Host "WEAK: Very weak or no signal at APRS frequency." -ForegroundColor Red
            }
        }
    } catch {
        Write-Host "ERROR: Failed to run rtl_power" -ForegroundColor Red
    }

} elseif ($UseSDSharp) {
    Write-Host "`nSDR# Setup Instructions:" -ForegroundColor Yellow
    Write-Host "1. Download SDR# from: https://airspy.com/download/" -ForegroundColor White
    Write-Host "2. Extract to a folder" -ForegroundColor White
    Write-Host "3. Run SDRSharp.exe" -ForegroundColor White
    Write-Host "4. Configure:" -ForegroundColor White
    Write-Host "   - Source: RTL-SDR (USB)" -ForegroundColor White
    Write-Host "   - Frequency: 144.390000 MHz" -ForegroundColor White
    Write-Host "   - Filter: NFM, 12 kHz" -ForegroundColor White
    Write-Host "   - RF Gain: 30-40 dB" -ForegroundColor White
    Write-Host "5. Look for signal peaks at 144.390 MHz" -ForegroundColor White

} else {
    Write-Host "`nQuick Audio Test (listen for APRS tones):" -ForegroundColor Yellow
    Write-Host "Press Ctrl+C to stop..." -ForegroundColor Yellow

    try {
        # Start rtl_fm in background
        $process = Start-Process -FilePath "rtl_fm" -ArgumentList "-f 144.390M -s 22050 -r 22050 -" -NoNewWindow -PassThru -RedirectStandardOutput "nul"

        Write-Host "RTL-FM started. Listening for 10 seconds..." -ForegroundColor Green
        Start-Sleep -Seconds 10

        # Stop the process
        Stop-Process -Id $process.Id -Force
        Write-Host "Test complete. If you heard data tones, APRS signals are present!" -ForegroundColor Green

    } catch {
        Write-Host "ERROR: Failed to run audio test" -ForegroundColor Red
    }
}

Write-Host "`nNext Steps:" -ForegroundColor Cyan
Write-Host "- If no signal: Check antenna, location, or frequency" -ForegroundColor White
Write-Host "- If signal present: Run 'python aprs_receiver_cli.py'" -ForegroundColor White
Write-Host "- For visual analysis: Use SDR# or GQRX" -ForegroundColor White