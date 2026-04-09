# Quick Start Guide - Windows Setup

## Step 1: Install RTL-SDR Drivers

### Option A: Using zadig (Recommended)
1. Download zadig from: https://zadig.akeo.ie/
2. Run zadig.exe
3. Select your NooElec RTL-SDR from the dropdown (may say "RTL2832U" or similar)
4. Select "WinUSB" driver
5. Click "Install" or "Replace Driver"
6. Wait for installation to complete

### Option B: Using Official Drivers
1. Download: https://github.com/osmocom/rtl-sdr/releases
2. Find the Windows driver package
3. Follow the installer

## Step 2: Install Python (if needed)

1. Download Python 3.8+ from https://www.python.org/downloads/
2. Run the installer
3. **Important:** Check "Add Python to PATH"
4. Click "Install Now"

## Step 3: Create Working Directory

```powershell
# Open PowerShell as Administrator
# Navigate to your project folder
cd f:\source\aprs-sdr
```

## Step 4: Create Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If you get an error about execution policy, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then run the Activate script again.

## Step 5: Install Dependencies

```powershell
pip install -r requirements.txt
```

## Step 6: Test Your Setup

```powershell
python setup_check.py
```

Output should look like:
```
============================================================
APRS Receiver - Setup Checker
============================================================

Checking Python version...
  ✓ Python 3.9

Checking Python packages...
  ✓ numpy
  ✓ scipy
  ✓ pyrtlsdr
  ✓ aprslib

Testing SDR connection...
  ✓ SDR connected: Generic RTL2832U OEM
    - Sample rates available:
      1.02 MHz
      2.00 MHz
      2.40 MHz
      2.80 MHz

============================================================
Setup Summary:
============================================================
  ✓ PASS - Python Version
  ✓ PASS - Python Packages
  ✓ PASS - SDR Connection

✓ All checks passed! Ready to receive APRS packets.
```

## Step 7: Run the Receiver

Choose one of the three implementations:

### Best for Most Users (Production Version)
```powershell
python aprs_receiver_prod.py
```

### Alternative Implementations
```powershell
# Full-featured version
python aprs_receiver.py

# Simple/quick start version
python aprs_receiver_simple.py
```

## Expected Output

Once running, you should see:

```
============================================================
APRS Weather Packet Receiver (Production)
Frequency: 144.390 MHz
============================================================

[INFO] Starting APRS weather packet receiver...
[INFO] Listening for packets on 144.390 MHz
[INFO] Press Ctrl+C to stop

────────────────────────────────────
Packet #1 at 2024-01-15 14:32:45
  Raw:  7E9E8CA0A0B2E09E8CA0B0E0AE96E40...
  From:        N0CALL-1
  Position:    39.7384°, -105.2245°
  Temperature: 22.5 °C
  Humidity:    65 %
  Wind Speed:  5.2 mph
  Wind Direction: 180 °
```

## Troubleshooting

### Issue: "Failed to connect to SDR"

**Solution:**
1. Check Device Manager (Win+X → Device Manager)
2. Look for "Universal Serial Bus devices" → "RTL2832U"
3. If it has a warning icon:
   - Right-click → Uninstall device
   - Unplug USB
   - Wait 10 seconds
   - Plug USB back in
   - Windows should reinstall
4. Try different USB port (USB 3.0 preferred)
5. Restart the computer

### Issue: "Module not found: rtlsdr"

**Solution:**
```powershell
# Make sure venv is activated (you should see (venv) in prompt)
pip install pyrtlsdr

# If still not working, try:
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Issue: "Permission denied" or "Can't open device"

**Solution:**
- Close all other USB device software
- Make sure no other SDR application is running
- Close GQRX if you have it open

### Issue: No packets received / Constant timeouts

**Solution:**
1. Move SDR closer to window
2. Check your antenna is properly connected
3. Try GQRX first to verify SDR and antenna work:
   - Download: https://gqrx.dk/
   - Tune to 144.390 MHz
   - If you hear APRS data sounds, your hardware works
4. Local APRS activity may be low - check https://aprs.fi/ for your area

## Tips for Better Reception

1. **Antenna:** External antenna works much better than USB antenna
   - Consider: Discone, 2m vertical, or simple dipole
   
2. **Placement:** Put SDR near window, away from metal objects

3. **Timing:** APRS activity varies by time of day
   - Morning and evening usually have more activity

4. **Distance:** Range typically 10-30 km depending on antenna

5. **Verification:** Check APRS.fi to see what stations are nearby

## Getting Help

If you have issues:

1. Check the main README.md for detailed information
2. Visit https://aprs.org/ for protocol info
3. Try GQRX (https://gqrx.dk/) to verify your hardware works
4. Check the rtl-sdr documentation: https://osmocom.org/projects/rtl-sdr/

## Next Steps

- Monitor APRS weather data in real-time
- Log packets to a database
- Create alerts for severe weather
- Integrate with other applications
- Build a web dashboard

Enjoy receiving APRS weather packets!
