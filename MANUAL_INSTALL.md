# Manual APRS Tools Installation (Windows)
# If the automated script fails, follow these steps

## Step 1: Install rtl-sdr Tools

### Option A: Download from GitHub
1. Go to: https://github.com/osmocom/rtl-sdr/releases
2. Download: `rtl-sdr-2.0.1-win64.zip` (or latest)
3. Extract to: `C:\Tools\rtl-sdr`
4. Add to PATH:
   - Right-click "This PC" → Properties → Advanced system settings
   - Environment Variables → User variables → Path → Edit
   - Add: `C:\Tools\rtl-sdr`

### Option B: Use Scoop (if working)
```powershell
scoop bucket add extras
scoop install rtl-sdr
```

## Step 2: Install direwolf

1. Go to: https://github.com/wb2osz/direwolf/releases
2. Download: `direwolf-1.7.0-x86_64.zip` (or latest Windows x64)
3. Extract to: `C:\Tools\direwolf`
4. Add to PATH: `C:\Tools\direwolf`

## Step 3: Verify Installation

Open a new PowerShell/Command Prompt and run:

```powershell
rtl_fm --help
direwolf --help
rtl_test -t
```

All should show help output.

## Step 4: Test APRS Receiver

```powershell
cd f:\source\aprs-sdr
python aprs_receiver_cli.py
```

## Troubleshooting

### "rtl_fm not found"
- Check PATH includes the rtl-sdr directory
- Try full path: `C:\Tools\rtl-sdr\rtl_fm.exe --help`

### "direwolf not found"
- Check PATH includes the direwolf directory
- Try full path: `C:\Tools\direwolf\direwolf.exe --help`

### No APRS packets
- Check antenna connection
- Verify SDR with: `rtl_test -t`
- Check local APRS activity on https://aprs.fi/

### Permission errors
- Run PowerShell/Command Prompt as Administrator
- Check antivirus isn't blocking the executables

## Alternative: Use SDR# + Virtual Audio Cable

If command-line tools don't work:

1. Install SDR#: https://airspy.com/download/
2. Install Virtual Audio Cable: https://vb-audio.com/Cable/
3. Tune to 144.390 MHz in SDR#
4. Route audio to VAC
5. Use direwolf with VAC as input

This gives you a GUI SDR interface with the same APRS decoding.