#!/usr/bin/env python3

import subprocess
import sys

def run_test(domain, description):
    """Run test and print results"""
    print(f"\n{'='*60}")
    print(f"TEST: {description}")
    print(f"Domain: {domain}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(
            [sys.executable, "ssl_checker.py", domain],
            capture_output=True,
            text=True,
            timeout=15
        )
        
        print("OUTPUT:")
        print(result.stdout if result.stdout else result.stderr)
        print(f"Exit Code: {result.returncode}")
        
    except subprocess.TimeoutExpired:
        print("ERROR: Test timed out")
    except Exception as e:
        print(f"ERROR: {e}")

def main():
    """Run comprehensive tests"""
    print("SSL/TLS Certificate Checker - Test Suite")
    print("="*60)
    
    tests = [
        ("google.com", "Modern TLS 1.3 website"),
        ("github.com", "Popular development platform"),
        ("https://www.cloudflare.com", "URL format with https://"),
        ("invalid-domain.xyz", "Error handling - invalid domain"),
    ]
    
    for domain, description in tests:
        run_test(domain, description)
    
    print(f"\n{'='*60}")
    print("All tests completed!")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
