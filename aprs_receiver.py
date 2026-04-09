#!/usr/bin/env python3
"""
APRS Weather Packet Receiver
Connects to a NooElec SDR, tunes to 144.390 MHz, and decodes APRS weather packets.
"""

import sys
import numpy as np
from scipy import signal
from rtlsdr import RtlSdr
import aprslib
import struct
import time
from collections import deque


class APRSWeatherReceiver:
    """Receives and decodes APRS weather packets from SDR"""
    
    # APRS uses 1200 baud Bell 202 FSK
    APRS_FREQ = 144.390e6  # 144.390 MHz
    BAUD_RATE = 1200
    SAMPLE_RATE = 2.4e6   # 2.4 MHz (good for RTL-SDR)
    CENTER_FREQ_OFFSET = 50e3  # 50 kHz offset to avoid DC
    
    # FSK tones
    MARK_FREQ = 1200  # Hz (binary 1)
    SPACE_FREQ = 2200  # Hz (binary 0)
    
    def __init__(self, device_index=0):
        """Initialize SDR connection"""
        try:
            self.sdr = RtlSdr(device_index)
            print(f"[+] Connected to SDR: {self.sdr.get_device_info()}")
        except Exception as e:
            print(f"[-] Failed to connect to SDR: {e}")
            print("    Make sure your NooElec SDR is connected and drivers are installed")
            sys.exit(1)
        
        # Configure SDR
        self.sdr.sample_rate = int(self.SAMPLE_RATE)
        self.sdr.center_freq = int(self.APRS_FREQ + self.CENTER_FREQ_OFFSET)
        self.sdr.gain = 'auto'
        
        print(f"[+] Sample rate: {self.sdr.sample_rate / 1e6:.1f} MHz")
        print(f"[+] Center frequency: {self.sdr.center_freq / 1e6:.4f} MHz")
        print(f"[+] Sampling at 144.390 MHz (APRS)")
        
        # Demodulation state
        self.bit_buffer = deque(maxlen=100)
        self.frame_buffer = bytearray()
        
    def create_fsk_filters(self):
        """Create matched filters for Bell 202 FSK"""
        samples_per_bit = int(self.SAMPLE_RATE / self.BAUD_RATE)
        
        # Time vector for one bit period
        t = np.arange(samples_per_bit) / self.SAMPLE_RATE
        
        # Create filter for MARK (1200 Hz)
        mark_filter = np.exp(1j * 2 * np.pi * self.MARK_FREQ * t)
        mark_filter = mark_filter / np.sum(np.abs(mark_filter))
        
        # Create filter for SPACE (2200 Hz)
        space_filter = np.exp(1j * 2 * np.pi * self.SPACE_FREQ * t)
        space_filter = space_filter / np.sum(np.abs(space_filter))
        
        return mark_filter, space_filter, samples_per_bit
    
    def demodulate_fsk(self, iq_samples):
        """Demodulate FSK signal to bits"""
        mark_filter, space_filter, samples_per_bit = self.create_fsk_filters()
        
        bits = []
        for i in range(0, len(iq_samples) - samples_per_bit, samples_per_bit):
            chunk = iq_samples[i:i + samples_per_bit]
            
            # Correlate with both filters
            mark_corr = np.abs(np.sum(chunk * np.conj(mark_filter)))
            space_corr = np.abs(np.sum(chunk * np.conj(space_filter)))
            
            # Decide based on which correlation is stronger
            bit = 0 if mark_corr > space_corr else 1
            bits.append(bit)
        
        return bits
    
    def find_frame_sync(self):
        """Look for APRS frame synchronization pattern (0x7E)"""
        # APRS frames start with 0x7E (01111110)
        # After bit stuffing, look for multiple 0x7E bytes
        if len(self.bit_buffer) < 16:
            return False
        
        bits = list(self.bit_buffer)
        # Check for frame delimiter pattern
        for i in range(len(bits) - 8):
            byte_val = 0
            for j in range(8):
                byte_val = (byte_val << 1) | bits[i + j]
            if byte_val == 0x7E:
                return True
        return False
    
    def bits_to_bytes(self, bits):
        """Convert bit stream to bytes with AX.25 bit stuffing removal"""
        bytes_data = bytearray()
        i = 0
        consecutive_ones = 0
        
        while i < len(bits):
            if bits[i] == 1:
                consecutive_ones += 1
            else:
                consecutive_ones = 0
            
            # Handle bit stuffing (insert a 0 after 5 consecutive 1s)
            if consecutive_ones == 5 and i + 1 < len(bits) and bits[i + 1] == 0:
                i += 2  # Skip the stuffed bit
                consecutive_ones = 0
                continue
            
            # Collect bits into bytes (LSB first)
            if len(bytes_data) * 8 + (i % 8) < len(bits):
                byte_idx = len(bytes_data)
                bit_idx = i % 8
                if bit_idx == 0:
                    bytes_data.append(0)
                bytes_data[byte_idx] |= (bits[i] << bit_idx)
            
            i += 1
            if (i % 8) == 0:
                bytes_data.append(0)
        
        return bytes_data
    
    def decode_aprs_packet(self, data):
        """Decode APRS packet and extract information"""
        try:
            decoded = aprslib.parse(data)
            return decoded
        except Exception as e:
            return None
    
    def extract_weather_info(self, packet):
        """Extract weather information from APRS packet"""
        weather_info = {}
        
        if isinstance(packet, dict):
            # Common APRS weather fields
            weather_fields = {
                'temperature': '_temperature_c',
                'humidity': '_humidity',
                'pressure': '_pressure',
                'wind_speed': '_wind_speed',
                'wind_direction': '_wind_direction',
                'rainfall_1h': '_rain_1h',
                'rainfall_24h': '_rain_24h'
            }
            
            for key, aprs_key in weather_fields.items():
                if aprs_key in packet:
                    weather_info[key] = packet[aprs_key]
            
            # Also include standard fields
            if 'from' in packet:
                weather_info['station'] = packet['from']
            if 'latitude' in packet:
                weather_info['latitude'] = packet['latitude']
            if 'longitude' in packet:
                weather_info['longitude'] = packet['longitude']
            if 'comment' in packet:
                weather_info['comment'] = packet['comment']
        
        return weather_info
    
    def receive(self, duration=None):
        """Main receive loop"""
        print("\n[+] Starting APRS packet reception...")
        print("[*] Listening on 144.390 MHz for APRS weather packets")
        print("[*] Press Ctrl+C to stop\n")
        
        start_time = time.time()
        packets_received = 0
        
        try:
            while True:
                if duration and (time.time() - start_time) > duration:
                    break
                
                # Read samples from SDR
                samples = self.sdr.read_samples(256 * 1024)
                
                # Demodulate FSK
                bits = self.demodulate_fsk(samples)
                self.bit_buffer.extend(bits)
                
                # Try to find and decode frames
                if len(self.bit_buffer) >= 200:
                    bits_list = list(self.bit_buffer)
                    
                    # Look for APRS packets
                    for start_idx in range(0, len(bits_list) - 80, 8):
                        # Try to extract 80-bit chunks
                        chunk_bits = bits_list[start_idx:start_idx + 80]
                        if len(chunk_bits) < 80:
                            continue
                        
                        # Convert to bytes
                        try:
                            raw_bytes = bytearray()
                            for i in range(0, min(80, len(chunk_bits)), 8):
                                byte_val = 0
                                for j in range(8):
                                    if i + j < len(chunk_bits):
                                        byte_val = (byte_val << 1) | chunk_bits[i + j]
                                raw_bytes.append(byte_val)
                            
                            if len(raw_bytes) > 4:
                                # Try to decode as APRS
                                raw_hex = ' '.join(f'{b:02X}' for b in raw_bytes)
                                
                                # Attempt APRS decode
                                decoded = self.decode_aprs_packet(raw_bytes)
                                if decoded:
                                    packets_received += 1
                                    print(f"\n[+] APRS Packet #{packets_received} received at {time.strftime('%H:%M:%S')}")
                                    print(f"    Raw data: {raw_hex}")
                                    print(f"    Source: {decoded.get('from', 'Unknown')}")
                                    
                                    # Extract weather data
                                    weather = self.extract_weather_info(decoded)
                                    if weather:
                                        print("    Decoded Weather Data:")
                                        for key, value in weather.items():
                                            print(f"        {key}: {value}")
                                    else:
                                        print(f"    Decoded: {decoded}")
                        except:
                            pass
        
        except KeyboardInterrupt:
            print("\n[*] Reception stopped by user")
        except Exception as e:
            print(f"[-] Error during reception: {e}")
        finally:
            self.sdr.close()
            print(f"\n[+] SDR closed. Received {packets_received} packets")


def main():
    """Main entry point"""
    print("=" * 60)
    print("APRS Weather Packet Receiver")
    print("Frequency: 144.390 MHz")
    print("=" * 60)
    
    # Create receiver instance
    receiver = APRSWeatherReceiver(device_index=0)
    
    # Start receiving
    receiver.receive()


if __name__ == '__main__':
    main()
