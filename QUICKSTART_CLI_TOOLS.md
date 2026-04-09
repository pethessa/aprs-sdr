# APRS Receiver - CLI Tools Setup (Windows)

## Overview

This quick-start guide uses **rtl_fm** and **direwolf** — industry-standard command-line tools that bypass Python library version conflicts.

- **rtl_fm**: Tunes the RTL-SDR dongle and outputs FM audio
- **direwolf**: Decodes APRS packets from the audio stream

## Installation

### Step 1: Install Scoop (if not already installed)

```powershell
# Open PowerShell as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
iwr -useb get.scoop.sh | iex
```

### Step 2: Run the Automated Installer

**Option A: PowerShell Script (Recommended)**
```powershell
cd f:\source\aprs-sdr
.\install_tools.ps1
```

**Option B: Batch File**
```cmd
cd f:\source\aprs-sdr
install_tools.bat
```

Both scripts will:
- Install Scoop (if needed)
- Add required buckets
- Install rtl-sdr tools
- Download and install direwolf from GitHub releases
- Add tools to PATH
- Verify installation

### Manual Installation (Alternative)

If the automated script fails, see `MANUAL_INSTALL.md` for step-by-step instructions.

**Quick Manual Steps:**
1. Download rtl-sdr: https://github.com/osmocom/rtl-sdr/releases → `rtl-sdr-2.0.1-win64.zip`
2. Download direwolf: https://github.com/wb2osz/direwolf/releases → `direwolf-1.7.0-x86_64.zip`
3. Extract both to folders like `C:\Tools\rtl-sdr` and `C:\Tools\direwolf`
4. Add both folders to your PATH environment variable
5. Restart PowerShell and verify with `rtl_fm --help` and `direwolf --help`

### Step 3: Verify Installation

```powershell
cd f:\source\aprs-sdr
python test_tools.py
```

This will test:
- rtl_fm functionality
- direwolf functionality  
- SDR device connection

Expected output:
```
==================================================
APRS Tools Test
==================================================

Testing rtl_fm...
✓ rtl_fm is working

Testing direwolf...
✓ direwolf is working

Testing SDR connection...
✓ SDR device found

==================================================
Test Results:
==================================================
  ✓ PASS - rtl_fm
  ✓ PASS - direwolf
  ✓ PASS - SDR Connection

🎉 All tests passed! Ready to receive APRS packets.
Run: python aprs_receiver_cli.py
```

## Quick Start

### Run the APRS Receiver

```powershell
cd f:\source\aprs-sdr
python aprs_receiver_cli.py
```

Expected output:
```
============================================================
APRS Weather Receiver (CLI Tools)
Using: rtl_fm + direwolf
============================================================

Checking required tools...
  ✓ rtl_fm            - RTL-SDR FM receiver
  ✓ direwolf          - APRS decoder

Checking SDR connection...
  ✓ SDR device found

============================================================
Starting APRS Reception
Frequency: 144.390 MHz
============================================================

[*] Starting rtl_fm (144.390 MHz)...
[*] Starting direwolf (APRS decoder)...
[+] Reception started. Listening for APRS packets...
[*] Press Ctrl+C to stop

[14:32:45] Packet #1
  [0] N0CALL-11>APRS,RELAY,qAS,IGATE:/233534h3458.84N/08425.67W'270/008/A=001234

[14:33:12] Packet #2
  [0] K0ABC-1>APRS,WB4PIN*,qAS,N4XWC:/233545h3500.00N/08500.00W>270/050...
```

Press `Ctrl+C` to stop.

## How It Works

```
┌─────────────────┐
│   RTL-SDR       │
│   Dongle        │
└────────┬────────┘
         │ USB
         ▼
   ┌──────────────────┐
   │  rtl_fm          │  Tunes to 144.390 MHz
   │  (FM Receiver)   │  Outputs 22050 Hz audio
   └────────┬─────────┘
            │ Audio (piped)
            ▼
   ┌──────────────────┐
   │  direwolf        │  Decodes APRS packets
   │  (APRS Decoder)  │  Displays results
   └────────┬─────────┘
            │ Console output
            ▼
        Terminal
```

## Customization

### Change Frequency

Edit `aprs_receiver_cli.py` and modify this line:

```python
['rtl_fm', '-f', '144.390M', '-s', '22050', '-r', '22050', '-'],
```

Change `144.390M` to your desired frequency.

### Adjust Gain

Add gain parameter to rtl_fm:

```python
['rtl_fm', '-f', '144.390M', '-g', '25', '-s', '22050', '-r', '22050', '-'],
```

(Try values like 20, 25, 30, 40)

### Log to File

Modify the direwolf line to save output:

```python
'direwolf', '-r', '22050', '-n', '1', '-l', 'aprs_log.txt', '-'
```

## Troubleshooting

### "rtl_fm: command not found"

1. Verify Scoop installation:
   ```powershell
   scoop list
   ```

2. Reinstall:
   ```powershell
   scoop uninstall rtl-sdr
   scoop install rtl-sdr
   ```

3. Check PATH:
   ```powershell
   $env:PATH
   ```
   Should include Scoop's shims folder.

### "SDR device not found"

1. Check Device Manager for RTL2832U
2. Try different USB port (USB 3.0 preferred)
3. Close other RTL-SDR applications (GQRX, etc.)
4. Run `rtl_test -t` to verify:
   ```powershell
   rtl_test -t
   ```

### No APRS packets received

1. Check antenna is connected
2. Test with GQRX first: https://gqrx.dk/
3. Verify local APRS activity: https://aprs.fi/
4. Move closer to window or higher location

### "direwolf: command not found"

```powershell
scoop install direwolf
```

## Alternative: Manual Installation

If Scoop doesn't work for you:

1. **rtl-sdr**: https://github.com/osmocom/rtl-sdr/releases
   - Extract and add folder to PATH

2. **direwolf**: https://github.com/wb2osz/direwolf/releases
   - Extract and add folder to PATH

3. Restart PowerShell and verify:
   ```powershell
   rtl_fm --help
   direwolf --help
   ```

## Advanced Usage

### Decode and Save to File

```powershell
python aprs_receiver_cli.py > aprs_output.log 2>&1
```

### Monitor Only Weather Packets

Edit the filtering in `aprs_receiver_cli.py` to check for specific weather fields.

### Run in Background

```powershell
Start-Process python -ArgumentList 'aprs_receiver_cli.py'
```

## Next Steps

1. ✓ Install rtl-sdr and direwolf
2. ✓ Run `python aprs_receiver_cli.py`
3. ✓ Monitor APRS weather packets
4. Optional: Create batch script for automation
5. Optional: Log packets to database
6. Optional: Build web dashboard

## References

- rtl-sdr: https://osmocom.org/projects/rtl-sdr/
- direwolf: https://github.com/wb2osz/direwolf
- APRS: http://www.aprs.org/
- APRS.fi: https://aprs.fi/

---

This approach is **more reliable** than Python bindings because:
- ✓ No version conflicts
- ✓ Industry-standard tools
- ✓ Easy to troubleshoot
- ✓ Works across platforms
- ✓ No complex dependencies

Enjoy receiving APRS packets!
