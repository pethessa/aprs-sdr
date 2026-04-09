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
        except ImportError:
            print(f"  ✗ {pkg_name} (missing)")
            missing.append(pkg_name)
    
    if missing:
        print(f"\nInstall missing packages with:")
        print(f"  pip install {' '.join(missing)}")
        return False
    return True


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
    except ImportError:
        print("  ✗ Cannot import rtlsdr (install with: pip install pyrtlsdr)")
        return False


def show_usage():
    """Show usage information"""
    print("\n" + "="*60)
    print("APRS Weather Receiver - Quick Start")
    print("="*60)
    print("\nImplementations available:\n")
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
    
    print("="*60)
    print("Quick Start:")
    print("  1. python setup_check.py  (this script)")
    print("  2. pip install -r requirements.txt")
    print("  3. python aprs_receiver_prod.py")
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
    results.append(("SDR Connection", check_sdr_connection()))
    
    # Summary
    print("\n" + "="*60)
    print("Setup Summary:")
    print("="*60)
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status} - {name}")
    
    all_passed = all(result[1] for result in results)
    
    if all_passed:
        print("\n✓ All checks passed! Ready to receive APRS packets.")
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
    
    show_usage()
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
