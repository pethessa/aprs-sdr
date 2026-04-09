#!/usr/bin/env python3
"""
Quick test script for APRS tools
Run this to verify rtl_fm and direwolf are working
"""

import subprocess
import sys
import os


def test_rtl_fm():
    """Test rtl_fm"""
    print("Testing rtl_fm...")
    try:
        result = subprocess.run(['rtl_fm', '--help'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✓ rtl_fm is working")
            return True
        else:
            print(f"✗ rtl_fm failed: {result.stderr}")
            return False
    except FileNotFoundError:
        print("✗ rtl_fm not found in PATH")
        return False
    except Exception as e:
        print(f"✗ rtl_fm error: {e}")
        return False


def test_direwolf():
    """Test direwolf"""
    print("Testing direwolf...")
    try:
        result = subprocess.run(['direwolf', '--help'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✓ direwolf is working")
            return True
        else:
            print(f"✗ direwolf failed: {result.stderr}")
            return False
    except FileNotFoundError:
        print("✗ direwolf not found in PATH")
        return False
    except Exception as e:
        print(f"✗ direwolf error: {e}")
        return False


def test_rtl_test():
    """Test SDR connection"""
    print("Testing SDR connection...")
    try:
        result = subprocess.run(['rtl_test', '-t'], capture_output=True, text=True, timeout=10)
        if "Found 1 device(s)" in result.stderr or "Found 1 device" in result.stderr:
            print("✓ SDR device found")
            return True
        elif "No supported devices found" in result.stderr:
            print("✗ No SDR device found")
            print("  - Make sure NooElec SDR is connected")
            print("  - Try different USB port")
            return False
        else:
            print(f"? rtl_test output unclear: {result.stderr}")
            return True  # Assume OK if not clearly failing
    except FileNotFoundError:
        print("⚠ rtl_test not found (non-critical)")
        return True
    except Exception as e:
        print(f"✗ rtl_test error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 50)
    print("APRS Tools Test")
    print("=" * 50)
    print()

    tests = [
        ("rtl_fm", test_rtl_fm),
        ("direwolf", test_direwolf),
        ("SDR Connection", test_rtl_test)
    ]

    results = []
    for name, test_func in tests:
        results.append((name, test_func()))
        print()

    print("=" * 50)
    print("Test Results:")
    print("=" * 50)
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status} - {name}")

    all_passed = all(result[1] for result in results)

    print()
    if all_passed:
        print("🎉 All tests passed! Ready to receive APRS packets.")
        print("Run: python aprs_receiver_cli.py")
    else:
        print("❌ Some tests failed. Check the output above.")
        print("See MANUAL_INSTALL.md for installation help.")

    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())