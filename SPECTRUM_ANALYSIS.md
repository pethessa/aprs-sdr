# SDR Spectrum Analysis Tools
# Tools to visualize 144.390 MHz APRS signals

## Recommended: SDR# (SDR Sharp)

### Installation
1. Download from: https://airspy.com/download/
2. Extract to a folder (no installation needed)
3. Run `SDRSharp.exe`

### Setup for APRS
1. **Select RTL-SDR Source:**
   - Source: `RTL-SDR (USB)`
   - Sample Rate: `2.4 MSPS`

2. **Tune to APRS:**
   - Frequency: `144.390000` MHz
   - Filter Bandwidth: `12 kHz`
   - Filter Type: `NFM` (Narrow FM)

3. **Adjust Settings:**
   - RF Gain: Auto or 30-40 dB
   - AGC: On
   - Squelch: Off (to see all signals)

4. **View Spectrum:**
   - FFT Resolution: 8192 or higher
   - Zoom in on 144.390 MHz
   - Look for signal peaks around the frequency

### What to Look For
- **Signal Present:** Vertical line/peak at 144.390 MHz
- **Signal Strength:** Height of the peak (dB scale)
- **APRS Activity:** Peaks that appear/disappear (packets)
- **Noise Floor:** Background noise level

## Alternative: GQRX

### Installation
```bash
# On Windows, download from:
# https://github.com/gqrx-sdr/gqrx/releases
```

### Setup
1. Device: `RTL-SDR`
2. Sample Rate: `2.4 MSPS`
3. Frequency: `144390000` Hz
4. Demod: `NFM`
5. Filter: `12 kHz`

## Alternative: CubicSDR

### Installation
```bash
# Download from: https://github.com/cjcliffe/CubicSDR/releases
```

### Setup
1. Select RTL-SDR device
2. Tune to 144.390 MHz
3. Set demodulation to NFM

## Quick Test Commands

### Using rtl_power (spectrum analysis)
```bash
# Install rtl-sdr tools first, then:
rtl_power -f 144.0M:145.0M:1k -g 40 -i 10 -1 spectrum.csv
# This scans 144-145 MHz and saves to CSV
```

### Using rtl_fm with audio
```bash
rtl_fm -f 144.390M -s 22050 -r 22050 - | aplay
# Listen to APRS audio (should hear data tones)
```

## Troubleshooting

### No Signal Visible
- Check antenna connection
- Try different antenna position
- Increase RF gain
- Check frequency is exactly 144.390000 MHz

### Device Not Found
- Install WinUSB driver with zadig
- Try different USB port
- Close other SDR applications

### Poor Signal Quality
- Use better antenna (not just USB stub)
- Move closer to window
- Check for RF interference

## APRS Signal Characteristics

- **Frequency:** 144.390 MHz
- **Modulation:** FM
- **Bandwidth:** ~12 kHz
- **Data Rate:** 1200 baud
- **Audio Tones:** 1200 Hz (1), 2200 Hz (0)

You should see narrowband FM signals with occasional bursts of data tones when APRS packets are transmitted.