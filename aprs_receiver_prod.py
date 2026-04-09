#!/usr/bin/env python3
"""
Production APRS Weather Receiver - Robust implementation
Uses better signal processing and error handling for reliable packet reception.
"""

import sys
import numpy as np
from scipy import signal
from rtlsdr import RtlSdr
import aprslib
import time
import logging
from collections import deque


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)


class APRSWeatherReceiver:
    """Production APRS weather receiver with robust signal processing"""
    
    # Configuration
    APRS_FREQ = 144.390e6      # Hz
    SAMPLE_RATE = 1.024e6      # Hz (good balance for RTL-SDR)
    BAUD_RATE = 1200           # APRS rate in bps
    
    # FSK tone frequencies (Bell 202)
    MARK_FREQ = 1200           # Hz (binary 1)
    SPACE_FREQ = 2200          # Hz (binary 0)
    TONE_SPACING = SPACE_FREQ - MARK_FREQ
    
    # Detection thresholds
    BIT_CONFIDENCE_THRESHOLD = 0.3
    PACKET_TIMEOUT = 5  # seconds
    
    def __init__(self, device_index=0, gain='auto'):
        """Initialize SDR connection"""
        try:
            self.sdr = RtlSdr(device_index)
            info = self.sdr.get_device_info()
            logger.info(f"Connected to: {info}")
        except Exception as e:
            logger.error(f"Failed to connect to SDR: {e}")
            logger.error("Ensure NooElec SDR is connected and drivers are installed")
            sys.exit(1)
        
        # Configure SDR
        self.sdr.sample_rate = int(self.SAMPLE_RATE)
        self.sdr.center_freq = int(self.APRS_FREQ)
        self.sdr.gain = gain
        
        # Get actual settings
        logger.info(f"Sample rate: {self.sdr.sample_rate / 1e6:.3f} MHz")
        logger.info(f"Center frequency: {self.sdr.center_freq / 1e6:.6f} MHz")
        logger.info(f"Tuned for 144.390 MHz APRS")
        if gain == 'auto':
            logger.info("Gain: auto")
        else:
            logger.info(f"Gain: {self.sdr.gain} dB")
        
        # Processing buffers
        self.bit_queue = deque(maxlen=4096)
        self.last_packet_time = 0
        self.packet_count = 0
    
    def create_matched_filters(self):
        """Create matched filters for FSK demodulation"""
        samples_per_bit = int(self.SAMPLE_RATE / self.BAUD_RATE)
        
        # Time vector
        t = np.arange(samples_per_bit) / self.SAMPLE_RATE
        
        # Matched filters for each tone
        mark_filter = np.exp(1j * 2 * np.pi * self.MARK_FREQ * t)
        mark_filter = mark_filter / np.linalg.norm(mark_filter)
        
        space_filter = np.exp(1j * 2 * np.pi * self.SPACE_FREQ * t)
        space_filter = space_filter / np.linalg.norm(space_filter)
        
        return mark_filter, space_filter, samples_per_bit
    
    def demodulate_fsk(self, iq_samples):
        """FSK demodulation using matched filters"""
        mark_filter, space_filter, samples_per_bit = self.create_matched_filters()
        
        bits = []
        confidences = []
        
        for i in range(0, len(iq_samples) - samples_per_bit, samples_per_bit):
            frame = iq_samples[i:i + samples_per_bit]
            
            # Correlate with filters
            mark_energy = np.abs(np.sum(frame * np.conj(mark_filter)))
            space_energy = np.abs(np.sum(frame * np.conj(space_filter)))
            
            # Determine bit
            if mark_energy > space_energy:
                bit = 1
                confidence = (mark_energy - space_energy) / (mark_energy + space_energy + 1e-10)
            else:
                bit = 0
                confidence = (space_energy - mark_energy) / (mark_energy + space_energy + 1e-10)
            
            bits.append(bit)
            confidences.append(confidence)
        
        return bits, confidences
    
    def find_frame_boundaries(self):
        """Locate frame start/end in bit stream"""
        # APRS flag byte: 01111110 (0x7E)
        bits = list(self.bit_queue)
        flags = []
        
        if len(bits) < 8:
            return flags
        
        for i in range(len(bits) - 8):
            byte_val = sum(bits[i + j] << j for j in range(8))
            if byte_val == 0x7E:  # Flag pattern
                flags.append(i)
        
        return flags
    
    def extract_frame(self, start_idx, max_length=500):
        """Extract frame between flag markers"""
        bits = list(self.bit_queue)
        if start_idx >= len(bits):
            return None
        
        # Look for next flag or use max_length
        frame_bits = []
        for i in range(start_idx, min(start_idx + max_length, len(bits))):
            frame_bits.append(bits[i])
        
        return frame_bits
    
    def bits_to_bytes(self, bits):
        """Convert bit array to bytes (LSB first)"""
        frame = bytearray()
        for i in range(0, len(bits) - 8, 8):
            byte = sum(bits[i + j] << j for j in range(8))
            frame.append(byte)
        return frame
    
    def decode_packet(self, frame_bytes):
        """Attempt to decode APRS packet"""
        if len(frame_bytes) < 20:
            return None
        
        try:
            # Remove flags and ensure proper format
            if frame_bytes[0] != 0x7E:
                frame_bytes = b'\x7E' + frame_bytes
            if frame_bytes[-1] != 0x7E:
                frame_bytes = frame_bytes + b'\x7E'
            
            # Parse with aprslib
            packet = aprslib.parse(frame_bytes)
            return packet
        except aprslib.ParseError:
            return None
        except Exception as e:
            return None
    
    def format_weather_output(self, packet):
        """Format weather data for display"""
        output = []
        
        if not packet:
            return output
        
        # Source callsign
        if 'from' in packet:
            output.append(f"  From:        {packet['from']}")
        
        # Position
        if 'latitude' in packet and 'longitude' in packet:
            output.append(f"  Position:    {packet['latitude']:.4f}°, {packet['longitude']:.4f}°")
        
        # Weather fields
        weather_keys = [
            ('_temperature_c', 'Temperature', '°C'),
            ('_temperature_f', 'Temperature', '°F'),
            ('_humidity', 'Humidity', '%'),
            ('_pressure', 'Pressure', 'mb'),
            ('_wind_speed', 'Wind Speed', 'mph'),
            ('_wind_gust', 'Wind Gust', 'mph'),
            ('_wind_direction', 'Wind Direction', '°'),
            ('_rain_1h', 'Rain (1h)', 'in'),
            ('_rain_24h', 'Rain (24h)', 'in'),
        ]
        
        for key, label, unit in weather_keys:
            if key in packet:
                value = packet[key]
                output.append(f"  {label:17s}: {value} {unit}")
        
        # Comment/message
        if 'comment' in packet and packet['comment']:
            output.append(f"  Comment:      {packet['comment']}")
        
        return output
    
    def run(self, duration=None):
        """Main receive loop"""
        logger.info("Starting APRS weather packet receiver...")
        logger.info("Listening for packets on 144.390 MHz")
        logger.info("Press Ctrl+C to stop\n")
        
        start_time = time.time()
        last_display = 0
        
        try:
            while True:
                if duration and (time.time() - start_time) > duration:
                    break
                
                # Read samples from SDR
                try:
                    samples = self.sdr.read_samples(256 * 1024)
                except Exception as e:
                    logger.warning(f"Read error: {e}")
                    continue
                
                # Demodulate
                try:
                    bits, _ = self.demodulate_fsk(samples)
                    self.bit_queue.extend(bits)
                except Exception as e:
                    logger.warning(f"Demodulation error: {e}")
                    continue
                
                # Try to find and decode packets
                if len(self.bit_queue) > 200:
                    try:
                        flags = self.find_frame_boundaries()
                        
                        # Process each frame
                        for flag_idx in flags:
                            frame_bits = self.extract_frame(flag_idx)
                            if not frame_bits or len(frame_bits) < 80:
                                continue
                            
                            frame_bytes = self.bits_to_bytes(frame_bits)
                            packet = self.decode_packet(frame_bytes)
                            
                            if packet:
                                self.packet_count += 1
                                current_time = time.time()
                                
                                # Avoid duplicate packets
                                if current_time - self.last_packet_time >= 0.5:
                                    self.last_packet_time = current_time
                                    
                                    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
                                    logger.info(f"────────────────────────────────────")
                                    logger.info(f"Packet #{self.packet_count} at {timestamp}")
                                    logger.info(f"  Raw:  {frame_bytes.hex().upper()}")
                                    
                                    # Weather output
                                    weather = self.format_weather_output(packet)
                                    if weather:
                                        for line in weather:
                                            logger.info(line)
                                    else:
                                        logger.info(f"  Data: {packet}")
                    
                    except Exception as e:
                        logger.debug(f"Processing error: {e}")
                
                # Rate limiting
                time.sleep(0.01)
        
        except KeyboardInterrupt:
            logger.info("\nReception stopped by user")
        except Exception as e:
            logger.error(f"Fatal error: {e}")
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Close SDR and cleanup"""
        try:
            self.sdr.close()
        except:
            pass
        
        logger.info(f"\nTotal packets received: {self.packet_count}")
        logger.info("SDR closed")


def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("APRS Weather Packet Receiver (Production)")
    print("Frequency: 144.390 MHz")
    print("="*60 + "\n")
    
    try:
        receiver = APRSWeatherReceiver(device_index=0, gain='auto')
        receiver.run()
    except KeyboardInterrupt:
        print("\n")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
