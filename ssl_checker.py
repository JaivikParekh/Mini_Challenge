#!/usr/bin/env python3

import ssl
import socket
import json
import sys
import argparse
from datetime import datetime
from typing import Dict, Any, Optional


# Constants
DEFAULT_PORT = 443
TIMEOUT_SECONDS = 10


def validate_and_parse_url(url: str) -> str:
    # Remove common prefixes
    hostname = url.strip()
    hostname = hostname.replace('https://', '')
    hostname = hostname.replace('http://', '')
    
    # Remove port if specified
    if ':' in hostname:
        hostname = hostname.split(':')[0]
    
    # Remove path if present
    if '/' in hostname:
        hostname = hostname.split('/')[0]
    
    # Basic validation
    if not hostname or len(hostname) < 3:
        raise ValueError("Invalid hostname format")
    
    return hostname


def get_certificate_info(hostname: str, port: int = DEFAULT_PORT) -> Dict[str, Any]:
    context = ssl.create_default_context()
    
    # Create socket connection
    with socket.create_connection((hostname, port), timeout=TIMEOUT_SECONDS) as sock:
        # Wrap socket with SSL/TLS
        with context.wrap_socket(sock, server_hostname=hostname) as ssock:
            cert_dict = ssock.getpeercert()
            
            # Get negotiated protocol version
            protocol_version = ssock.version()
            
            # Extract issuer information
            issuer = dict(x[0] for x in cert_dict.get('issuer', []))
            issuer_name = issuer.get('organizationName', issuer.get('commonName', 'Unknown'))
            
            # Extract subject information
            subject = dict(x[0] for x in cert_dict.get('subject', []))
            subject_name = subject.get('commonName', hostname)
            
            # Parse expiry date
            expiry_str = cert_dict.get('notAfter', '')
            expiry_date = datetime.strptime(expiry_str, '%b %d %H:%M:%S %Y %Z')
            
            # Calculate days until expiry
            days_until_expiry = (expiry_date - datetime.utcnow()).days
            
            # Determine certificate status
            if days_until_expiry < 0:
                status = "expired"
            elif days_until_expiry < 30:
                status = "expiring_soon"
            else:
                status = "valid"
            
            return {
                "domain": hostname,
                "subject": subject_name,
                "issuer": issuer_name,
                "expiry": expiry_date.strftime('%Y-%m-%dT%H:%M:%SZ'),
                "days_until_expiry": days_until_expiry,
                "protocol_version": protocol_version,
                "status": status,
                "port": port
            }


def format_output(data: Dict[str, Any], pretty: bool = True) -> str:
    if pretty:
        return json.dumps(data, indent=2)
    return json.dumps(data)


def main():
    parser = argparse.ArgumentParser(
        description='Check SSL/TLS certificate details for a domain',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument(
        'domain',
        help='Domain URL to check (e.g., example.com or https://example.com)'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=DEFAULT_PORT,
        help=f'SSL port to connect to (default: {DEFAULT_PORT})'
    )
    
    parser.add_argument(
        '--compact',
        action='store_true',
        help='Output compact JSON (no pretty printing)'
    )
    
    args = parser.parse_args()
    
    try:
        hostname = validate_and_parse_url(args.domain)
        cert_info = get_certificate_info(hostname, args.port)
        output = format_output(cert_info, pretty=not args.compact)
        print(output)

        if cert_info['status'] == 'expired':
            sys.exit(2)
        elif cert_info['status'] == 'expiring_soon':
            sys.exit(1)
        else:
            sys.exit(0)
            
    except socket.gaierror:
        error_output = {
            "domain": args.domain,
            "error": "DNS resolution failed - hostname not found",
            "status": "failed"
        }
        print(format_output(error_output, pretty=not args.compact), file=sys.stderr)
        sys.exit(3)
        
    except socket.timeout:
        error_output = {
            "domain": args.domain,
            "error": f"Connection timeout after {TIMEOUT_SECONDS} seconds",
            "status": "failed"
        }
        print(format_output(error_output, pretty=not args.compact), file=sys.stderr)
        sys.exit(3)
        
    except ssl.SSLError as e:
        error_output = {
            "domain": args.domain,
            "error": f"SSL/TLS error: {str(e)}",
            "status": "failed"
        }
        print(format_output(error_output, pretty=not args.compact), file=sys.stderr)
        sys.exit(3)
        
    except ConnectionRefusedError:
        error_output = {
            "domain": args.domain,
            "error": f"Connection refused on port {args.port}",
            "status": "failed"
        }
        print(format_output(error_output, pretty=not args.compact), file=sys.stderr)
        sys.exit(3)
        
    except ValueError as e:
        error_output = {
            "domain": args.domain,
            "error": f"Invalid input: {str(e)}",
            "status": "failed"
        }
        print(format_output(error_output, pretty=not args.compact), file=sys.stderr)
        sys.exit(3)
        
    except Exception as e:
        error_output = {
            "domain": args.domain,
            "error": f"Unexpected error: {str(e)}",
            "status": "failed"
        }
        print(format_output(error_output, pretty=not args.compact), file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
