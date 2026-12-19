# Network Diagnostic Toolkit

A Python command-line toolkit for basic network troubleshooting: DNS resolution, TCP service checks and HTTP/HTTPS endpoint checks with structured JSON reports.

## Features

- DNS hostname resolution with response time
- TCP port connectivity checks
- HTTP/HTTPS status and response-time checks
- Combined diagnostic report
- JSON output for documentation and automation
- Unit tests

## Usage

Resolve a hostname:

```bash
python network_diagnostic.py dns example.com
```

Check common services on a host you own or are authorised to test:

```bash
python network_diagnostic.py port 127.0.0.1 22 80 443
```

Check a website:

```bash
python network_diagnostic.py http https://example.com
```

Create a combined report:

```bash
python network_diagnostic.py report example.com --ports 80 443
```

## Run Tests

```bash
python -m unittest
```

## Responsible Use

Use this toolkit only on systems and networks you own or have permission to test.

## Technologies

- Python 3
- `socket`
- `urllib`
- `argparse`
- `unittest`

## Author

**Zeeshan Shahid** — BS Cyber Security student at the University of Lahore, CCNA training completed at Corvit Institute.
