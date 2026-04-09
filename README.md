# APRS Weather Packet Receiver

A Python application to receive and decode APRS (Automatic Packet Reporting System) weather packets using a NooElec RTL-SDR dongle tuned to 144.390 MHz.

## Features

- Connects to NooElec SDR via USB
- Tunes to 144.390 MHz (APRS frequency)
- Receives FM-modulated signals
- Demodulates 1200 baud Bell 202 FSK (Frequency Shift Keying)
- Decodes AX.25 frames
- Parses APRS weather data
- Displays raw packet data and decoded weather information
- Command-line interface with real-time output

## Requirements

### Hardware
- NooElec RTL-SDR or compatible RTL2832U-based USB dongle
- USB cable and computer with Python 3.8+

### Software
- Python 3.8 or higher
- SDR drivers (RTL-SDR drivers)

## Installation

### 1. Install RTL-SDR Drivers

**Windows:**
- Download and install from: https://github.com/osmocom/rtl-sdr
- Or use: `winget install rtlsdr` (if you have winget)

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install rtl-sdr librtlsdr-dev
```

**macOS:**
```bash
brew install librtlsdr
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

If you receive USB access errors on Linux, you may need to:
```bash
sudo usermod -a -G plugdev $USER
```

## Usage

### Primary Receiver (Full-Featured)

```bash
python aprs_receiver.py
```

This version includes:
- Complete FSK demodulation
- Frame synchronization detection
- AX.25 bit-stuffing handling
- Advanced signal processing

### Simple Receiver (Quick Start)

```bash
python aprs_receiver_simple.py
```

Simplified version with:
- Basic FM demodulation
- Faster startup
- Good for testing connectivity

## Output Example

```
============================================================
APRS Weather Packet Receiver
Frequency: 144.390 MHz
============================================================

[+] Connected to SDR: RTL2832U
[+] Sample rate: 2.4 MHz
[+] Center frequency: 144.390400 MHz
[+] Sampling at 144.390 MHz (APRS)

[+] Starting APRS packet reception...
[*] Listening on 144.390 MHz for APRS weather packets
[*] Press Ctrl+C to stop

[+] APRS Packet #1 received at 14:32:45
    Raw data: 7E 9E 8C A0 A0 B2 E0 9E 8C ...
    Source: N0CALL-1
    Decoded Weather Data:
        station: N0CALL-1
        temperature: 22.5
        humidity: 65
        wind_speed: 5.2
        wind_direction: 180
```

## Troubleshooting

### "Failed to connect to SDR"
1. Check that the NooElec SDR is connected to USB
2. Verify drivers are installed (search Device Manager for RTL2832)
3. Try a different USB port (preferably USB 3.0)
4. On Linux, check permissions: `ls -la /dev/bus/usb/*/`

### No packets received
1. Verify antenna is connected/properly tuned
2. Check signal strength in GQRX or similar app first
3. Try moving SDR closer to your APRS repeater
4. Some areas may have low APRS activity

### Import errors
1. Make sure virtual environment is activated
2. Reinstall requirements: `pip install -r requirements.txt --force-reinstall`

### "Permission denied" (Linux/macOS)
```bash
sudo usermod -a -G plugdev $USER
# Then log out and log back in
```

## APRS Basics

- **Frequency:** 144.390 MHz (North America)
- **Baud Rate:** 1200 bits/second
- **Modulation:** FM with FSK audio tones (1200 Hz = 1, 2200 Hz = 0)
- **Frame Format:** AX.25 protocol with APRS extensions
- **Weather**: Includes temperature, humidity, wind speed/direction, rainfall

## Protocol Details

The application decodes:
1. **AX.25 Frames:** The underlying packet protocol
2. **APRS Packets:** Weather and position data encoded in AX.25
3. **Weather Telemetry:** Temperature, humidity, pressure, wind data

## Common APRS Stations

Look for packets from:
- Weather stations (suffix -WX)
- Weather data (suffix -1 to -9)
- Repeaters and igates
- Mobile stations with weather instruments

## References

- APRS Protocol: http://www.aprs.org/protocol.html
- AX.25 Standard: http://www.ax25.net/
- RTL-SDR Docs: https://osmocom.org/projects/rtl-sdr/
- APRS.fi: https://aprs.fi/ (live APRS map)

## Notes

- Actual APRS reception range depends on antenna and local activity
- Weather packet frequency depends on your region and available stations
- Try tuning to 2 MHz (144.390 ± 0.5 MHz) to maximize signal capture
- Results may vary based on local RF environment and antenna quality

## License

This code is provided as-is for educational and experimentation purposes.

## Future Enhancements

- [ ] Web interface for live viewing
- [ ] Database logging of received packets
- [ ] Improved audio demodulation
- [ ] Multiple frequency scanning
- [ ] Integration with APRS.fi API
