# SSL/TLS Certificate Checker

A Python tool for inspecting SSL/TLS certificates to assess Post-Quantum Readiness by examining protocol versions, certificate validity, and issuer information.

## Requirements

- Python 3.7+
- No external dependencies (uses standard library only)

## Usage

```bash
# Basic usage
python ssl_checker.py google.com

# With full URL
python ssl_checker.py https://www.github.com

# Custom port
python ssl_checker.py example.com --port 8443

# Compact output
python ssl_checker.py domain.com --compact
```

## Output

```json
{
  "domain": "google.com",
  "subject": "*.google.com",
  "issuer": "Google Trust Services",
  "expiry": "2026-02-25T15:49:26Z",
  "days_until_expiry": 68,
  "protocol_version": "TLSv1.3",
  "status": "valid",
  "port": 443
}
```

## How It Works

1. **Input Parsing** - Validates and extracts hostname from URL
2. **SSL Handshake** - Establishes connection using Python's `ssl` and `socket` modules
3. **Certificate Extraction** - Retrieves issuer, expiry, and negotiated TLS protocol version
4. **JSON Output** - Returns structured data with error handling

## Exit Codes

- `0` - Certificate valid
- `1` - Certificate expiring soon (<30 days)
- `2` - Certificate expired
- `3` - Connection/execution error

## Post-Quantum Context

The tool identifies TLS protocol versions (1.2, 1.3) which is relevant for Post-Quantum Cryptography readiness. TLS 1.3 is designed for easier integration of quantum-safe cipher suites.

## Testing

```bash
python test_checker.py
```

---

**Built with:** Python standard library (`ssl`, `socket`, `json`, `argparse`)  
**Author:** Jaivik Parekh

