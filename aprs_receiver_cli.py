#!/usr/bin/env python3
"""
APRS Weather Receiver using rtl_fm + direwolf
No problematic Python rtlsdr bindings - uses command-line tools directly.
"""

import subprocess
import sys
import os
import signal
import time
from pathlib import Path


class APRSReceiverCLI:
    """APRS receiver using rtl_fm and direwolf"""
    
    def __init__(self):
        self.rtl_fm_process = None
        self.direwolf_process = None
        self.packet_count = 0
    
    def check_tools(self):
        """Check if rtl_fm and direwolf are available"""
        print("Checking required tools...")
        
        tools = {
            'rtl_fm': 'RTL-SDR FM receiver',
            'direwolf': 'APRS decoder'
        }
        
        missing = []
        for tool, description in tools.items():
            try:
                result = subprocess.run([tool, '--help'], capture_output=True, timeout=2)
                print(f"  ✓ {tool:15} - {description}")
            except (FileNotFoundError, subprocess.TimeoutExpired):
                print(f"  ✗ {tool:15} - {description} (NOT FOUND)")
                missing.append(tool)
        
        if missing:
            print(f"\nMissing tools: {', '.join(missing)}")
            print("\nInstall with:")
            print("  scoop install rtl-sdr")
            print("  scoop install direwolf")
            print("\nOr download from:")
            print("  rtl_fm: https://github.com/osmocom/rtl-sdr")
            print("  direwolf: https://github.com/wb2osz/direwolf/releases")
            return False
        
        return True
    
    def check_sdr(self):
        """Check if SDR is connected"""
        print("\nChecking SDR connection...")
        try:
            result = subprocess.run(['rtl_test', '-t'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("  ✓ SDR device found")
                return True
            else:
                print(f"  ✗ SDR test failed: {result.stderr}")
                return False
        except FileNotFoundError:
            print("  ⚠ rtl_test not found (non-critical)")
            print("    Attempting to continue anyway...")
            return True
        except Exception as e:
            print(f"  ✗ Error: {e}")
            return False
    
    def start_reception(self):
        """Start rtl_fm and direwolf processes"""
        print("\n" + "="*60)
        print("Starting APRS Reception")
        print("Frequency: 144.390 MHz")
        print("="*60 + "\n")
        
        try:
            # Start rtl_fm: tune to 144.390 MHz, output audio at 22050 Hz
            print("[*] Starting rtl_fm (144.390 MHz)...")
            self.rtl_fm_process = subprocess.Popen(
                ['rtl_fm', '-f', '147.150', '-s', '22050', '-r', '22050', '-'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                bufsize=4096
            )
            
            # Give rtl_fm time to start
            time.sleep(1)
            
            # Start direwolf: read from rtl_fm's stdout, decode APRS
            print("[*] Starting direwolf (APRS decoder)...")
            self.direwolf_process = subprocess.Popen(
                ['direwolf', '-r', '22050', '-n', '1', '-'],
                stdin=self.rtl_fm_process.stdout,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            
            # Close rtl_fm's stdout in parent so it gets EOF when direwolf closes
            self.rtl_fm_process.stdout.close()
            
            print("[+] Reception started. Listening for APRS packets...")
            print("[*] Press Ctrl+C to stop\n")
            
            # Read direwolf output
            self.read_output()
        
        except FileNotFoundError as e:
            print(f"[-] Tool not found: {e}")
            print("Please install rtl-sdr and direwolf")
            sys.exit(1)
        except Exception as e:
            print(f"[-] Error: {e}")
            sys.exit(1)
        finally:
            self.cleanup()
    
    def read_output(self):
        """Read and display direwolf output"""
        try:
            while True:
                if self.direwolf_process.poll() is not None:
                    break
                
                line = self.direwolf_process.stdout.readline()
                if not line:
                    break
                
                line = line.rstrip()
                
                # Filter and display relevant APRS data
                if line:
                    # direwolf output format:
                    # [0] NQ4F-11>APRS,WB4PIN-1*,qAS,N4XWC:/233534h3458.84N/08425.67W'270/008...
                    if '>' in line and 'APRS' in line:
                        self.packet_count += 1
                        timestamp = time.strftime('%H:%M:%S')
                        print(f"[{timestamp}] Packet #{self.packet_count}")
                        print(f"  {line}")
                        print()
                    elif 'Error' in line or 'error' in line or 'ERROR' in line:
                        print(f"[!] {line}")
                    elif line.startswith('['):
                        # Status line from direwolf
                        print(f"[d] {line}")
        
        except KeyboardInterrupt:
            print("\n[*] Stopped by user")
        except Exception as e:
            print(f"[-] Read error: {e}")
    
    def cleanup(self):
        """Clean up processes"""
        print("\n[*] Cleaning up...")
        
        if self.direwolf_process:
            try:
                self.direwolf_process.terminate()
                self.direwolf_process.wait(timeout=2)
            except:
                self.direwolf_process.kill()
        
        if self.rtl_fm_process:
            try:
                self.rtl_fm_process.terminate()
                self.rtl_fm_process.wait(timeout=2)
            except:
                self.rtl_fm_process.kill()
        
        print(f"[+] Received {self.packet_count} APRS packets")
        print("[+] Shutdown complete")


def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("APRS Weather Receiver (CLI Tools)")
    print("Using: rtl_fm + direwolf")
    print("="*60 + "\n")
    
    receiver = APRSReceiverCLI()
    
    if not receiver.check_tools():
        sys.exit(1)
    
    if not receiver.check_sdr():
        print("\n[!] Warning: SDR check failed, but proceeding anyway...")
    
    receiver.start_reception()


if __name__ == '__main__':
    main()
