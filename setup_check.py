#!/usr/bin/env python3
"""
APRS Receiver - Quick Setup and Configuration Tool
Tests SDR connectivity and helps with initial configuration
"""

import sys
import os


def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    if sys.version_info < (3, 8):
        print(f"  ✗ Python {sys.version_info.major}.{sys.version_info.minor} detected (3.8+ required)")
        return False
    print(f"  ✓ Python {sys.version_info.major}.{sys.version_info.minor}")
    return True


def check_rtlsdr_native_library():
    """Detect Windows native RTL-SDR DLL issues for rtlsdr."""
    if os.name != 'nt':
        return

    dll_paths = {
        'librtlsdr.dll': os.path.join(os.getcwd(), 'librtlsdr.dll'),
        'libusb-1.0.dll': os.path.join(os.getcwd(), 'libusb-1.0.dll'),
    }
    found_any = False

    for dll_name, path in dll_paths.items():
        if os.path.exists(path):
            if not found_any:
                print("\nWindows native DLL check:")
                found_any = True
            print(f"  ✓ Found {dll_name} in current folder: {path}")

    if found_any:
        print("  If loading still fails, copy these DLLs to one of:")
        print("    - C:\\Windows\\System32")
        print("    - <your-venv>\\Lib\\site-packages\\rtlsdr")
        print("  Then restart PowerShell and rerun the test.")
    else:
        print("\nWindows native DLL check:")
        print("  ✗ No librtlsdr.dll or libusb-1.0.dll found in the current folder.")
        print("  Download both from https://github.com/osmocom/rtl-sdr/releases and place them on PATH.")


def check_imports():
    """Check required Python packages"""
    print("\nChecking Python packages...")
    packages = {
        'numpy': 'numpy',
        'scipy': 'scipy',
        'rtlsdr': 'pyrtlsdr',
        'aprslib': 'aprslib'
    }
    
    missing = []
    for import_name, pkg_name in packages.items():
        try:
            __import__(import_name)
            print(f"  ✓ {pkg_name}")
        except ImportError as e:
            if import_name == 'rtlsdr' and 'librtlsdr' in str(e):
                print(f"  ✗ {pkg_name} is installed, but the native librtlsdr library failed to load.")
                print("    - Ensure librtlsdr.dll and libusb-1.0.dll are available to Windows.")
                print("    - Copy them to C:\\Windows\\System32 or your venv site-packages\\rtlsdr.")
                print("    - Make sure the DLL bitness matches your Python interpreter.")
                check_rtlsdr_native_library()
                missing.append(pkg_name)
            else:
                print(f"  ✗ {pkg_name} (missing)")
                missing.append(pkg_name)
    
    if missing:
        print(f"\nInstall missing packages with:")
        print(f"  pip install {' '.join(missing)}")
        return False
    return True


def check_cli_tools():
    """Check for rtl_fm and direwolf command-line tools"""
    import subprocess
    
    print("\nChecking CLI Tools (Alternative: rtl_fm + direwolf)...")
    tools = {
        'rtl_fm': 'RTL-SDR FM receiver',
        'direwolf': 'APRS decoder',
        'rtl_test': 'SDR device tester'
    }
    
    found_tools = {}
    for tool, desc in tools.items():
        try:
            subprocess.run([tool, '--help'], capture_output=True, timeout=2)
            print(f"  ✓ {tool:15} - {desc}")
            found_tools[tool] = True
        except (FileNotFoundError, subprocess.TimeoutExpired):
            print(f"  ✗ {tool:15} - {desc}")
            found_tools[tool] = False
    
    if found_tools.get('rtl_fm') and found_tools.get('direwolf'):
        print("  → You can use: python aprs_receiver_cli.py")
        return True
    else:
        print("  Install with: .\\install_tools.ps1")
        print("  Or manually: see QUICKSTART_CLI_TOOLS.md")
        print("  Note: direwolf is not available in scoop - script downloads from GitHub")
        return False


def check_sdr_connection():
    """Test SDR connection"""
    print("\nTesting SDR connection...")
    try:
        from rtlsdr import RtlSdr
        try:
            sdr = RtlSdr(0)
            info = sdr.get_device_info()
            print(f"  ✓ SDR connected: {info}")
            print(f"    - Sample rates available:")
            
            # Show sample rates
            for rate in [1.024e6, 2e6, 2.4e6, 2.8e6]:
                try:
                    sdr.sample_rate = int(rate)
                    actual = sdr.sample_rate
                    print(f"      {actual / 1e6:.2f} MHz")
                except:
                    pass
            
            sdr.close()
            return True
        except Exception as e:
            print(f"  ✗ SDR not found: {e}")
            print("    Ensure:")
            print("      1. SDR is connected to USB")
            print("      2. USB drivers are installed")
            print("      3. No other SDR software is using the device")
            return False
    except ImportError as e:
        if 'librtlsdr' in str(e):
            print("  ✗ rtlsdr import failed because the native librtlsdr library could not be loaded.")
            print("    - Make sure librtlsdr.dll and libusb-1.0.dll are on PATH or in your venv site-packages\\rtlsdr.")
            print("    - Copy the DLLs to C:\\Windows\\System32 or the same folder as python.exe.")
            print("    - The DLL bitness must match your Python interpreter.")
            check_rtlsdr_native_library()
        else:
            print("  ✗ Cannot import rtlsdr (install with: pip install pyrtlsdr)")
        return False


def show_usage():
    """Show usage information"""
    print("\n" + "="*60)
    print("APRS Weather Receiver - Implementation Options")
    print("="*60)
    print("\nPython Implementations:\n")
    print("1. aprs_receiver_prod.py")
    print("   - Production-ready with robust signal processing")
    print("   - Best for reliable reception")
    print("   - Use: python aprs_receiver_prod.py\n")
    
    print("2. aprs_receiver.py")
    print("   - Full-featured with advanced FSK demodulation")
    print("   - Use: python aprs_receiver.py\n")
    
    print("3. aprs_receiver_simple.py")
    print("   - Simple but quick to start")
    print("   - Use: python aprs_receiver_simple.py\n")
    
    print("\nCLI Tools Implementation (Recommended):\n")
    print("4. aprs_receiver_cli.py  ⭐")
    print("   - Uses rtl_fm + direwolf (industry-standard)")
    print("   - No Python binding conflicts")
    print("   - Most reliable option")
    print("   - Setup: see QUICKSTART_CLI_TOOLS.md")
    print("   - Use: python aprs_receiver_cli.py\n")
    
    print("="*60)


def main():
    """Main setup check"""
    print("\n" + "="*60)
    print("APRS Receiver - Setup Checker")
    print("="*60 + "\n")
    
    results = []
    
    # Run checks
    results.append(("Python Version", check_python_version()))
    results.append(("Python Packages", check_imports()))
    results.append(("CLI Tools (rtl_fm + direwolf)", check_cli_tools()))
    results.append(("SDR Connection", check_sdr_connection()))
    
    # Summary
    print("\n" + "="*60)
    print("Setup Summary:")
    print("="*60)
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status} - {name}")
    
    # Check if we have at least one working path
    python_check = results[1][1]  # Python packages
    cli_check = results[2][1]     # CLI tools
    
    print("\n" + "="*60)
    if python_check or cli_check:
        print("✓ At least one APRS receiver option is available:")
        if python_check:
            print("  → python aprs_receiver_prod.py")
            print("  → python aprs_receiver.py")
            print("  → python aprs_receiver_simple.py")
        if cli_check:
            print("  → python aprs_receiver_cli.py (recommended)")
    else:
        print("✗ No receiver options available. Please fix the issues above.")
    
    print("="*60)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
