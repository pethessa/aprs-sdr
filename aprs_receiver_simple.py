#!/usr/bin/env python3
"""
Simple APRS Weather Receiver - Alternative implementation
This version is more practical for receiving real APRS packets.
"""

import sys
import numpy as np
from scipy import signal
from rtlsdr import RtlSdr
import aprslib
import time


class SimpleAPRSReceiver:
    """Simplified APRS receiver using better audio preprocessing"""
    
    APRS_FREQ = 144.390e6  # 144.390 MHz
    SAMPLE_RATE = 1.024e6  # 1.024 MHz
    
    def __init__(self, device_index=0):
        """Initialize SDR"""
        try:
            self.sdr = RtlSdr(device_index)
            print(f"[+] Connected to {self.sdr.get_device_info()}")
        except Exception as e:
            print(f"[-] Failed to connect to SDR: {e}")
            sys.exit(1)
        
        self.sdr.sample_rate = int(self.SAMPLE_RATE)
        self.sdr.center_freq = int(self.APRS_FREQ)
        self.sdr.gain = 'auto'
        
        print(f"[+] Sample rate: {self.sdr.sample_rate / 1e6:.2f} MHz")
        print(f"[+] Tuned to: {self.sdr.center_freq / 1e6:.4f} MHz (144.390 MHz APRS)")
    
    def fm_demodulate(self, iq_samples):
        """Demodulate FM signal"""
        # Compute phase difference
        phase = np.unwrap(np.angle(iq_samples))
        audio = np.diff(phase)
        
        # Audio rate decimation
        decimation = int(self.SAMPLE_RATE / 48000)
        audio = signal.decimate(audio, decimation)
        
        return audio
    
    def receive(self):
        """Receive and decode packets"""
        print("\n[+] Starting reception on 144.390 MHz")
        print("[*] Waiting for APRS weather packets...")
        print("[*] Press Ctrl+C to stop\n")
        
        packets_count = 0
        
        try:
            while True:
                try:
                    # Read samples
                    samples = self.sdr.read_samples(256 * 1024)
                    
                    # Demodulate FM
                    audio = self.fm_demodulate(samples)
                    
                    # Apply bandpass filter for 1200-2200 Hz (APRS FSK tones)
                    nyquist = 48000 / 2
                    low = 1000 / nyquist
                    high = 2300 / nyquist
                    b, a = signal.butter(4, [low, high], btype='band')
                    filtered = signal.filtfilt(b, a, audio)
                    
                    # Simple demodulation - look for threshold crossings
                    threshold = np.std(filtered) * 0.5
                    bits = (filtered > threshold).astype(int)
                    
                    # Try to extract frames
                    # Frame pattern in APRS: starts with flag (0x7E)
                    for i in range(0, len(bits) - 80, 16):
                        try:
                            chunk = bits[i:i+80]
                            if len(chunk) < 80:
                                continue
                            
                            # Convert bits to bytes
                            frame = bytearray()
                            for j in range(0, 80, 8):
                                byte = 0
                                for k in range(8):
                                    byte = (byte >> 1) | (int(chunk[j + k]) << 7)
                                frame.append(byte)
                            
                            # Try to parse as APRS
                            if frame[0] == 0x7E:  # Frame delimiter
                                try:
                                    decoded = aprslib.parse(frame)
                                    packets_count += 1
                                    
                                    print(f"\n[+] Packet #{packets_count} at {time.strftime('%H:%M:%S')}")
                                    print(f"    Raw: {frame.hex().upper()}")
                                    print(f"    From: {decoded.get('from', 'Unknown')}")
                                    
                                    # Display decoded data
                                    if 'latitude' in decoded:
                                        print(f"    Position: {decoded['latitude']:.4f}, {decoded['longitude']:.4f}")
                                    
                                    # Weather data
                                    for key in decoded:
                                        if 'temp' in key.lower() or 'hum' in key.lower() or 'wind' in key.lower():
                                            print(f"    {key}: {decoded[key]}")
                                    
                                    if 'comment' in decoded:
                                        print(f"    Comment: {decoded['comment']}")
                                
                                except aprslib.ParseError as e:
                                    # Not a valid APRS packet
                                    pass
                        except:
                            pass
                
                except Exception as e:
                    # Continue on error
                    pass
        
        except KeyboardInterrupt:
            print("\n[*] Stopped by user")
        finally:
            self.sdr.close()
            print(f"\n[+] Received {packets_count} packets")


def main():
    print("=" * 60)
    print("Simple APRS Weather Receiver")
    print("=" * 60)
    
    receiver = SimpleAPRSReceiver()
    receiver.receive()


if __name__ == '__main__':
    main()
