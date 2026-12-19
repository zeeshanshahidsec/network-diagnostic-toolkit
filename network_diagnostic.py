#!/usr/bin/env python3
"""Small network diagnostic toolkit for authorised troubleshooting.

Examples:
    python network_diagnostic.py dns example.com
    python network_diagnostic.py port 127.0.0.1 22 80 443
    python network_diagnostic.py http https://example.com
    python network_diagnostic.py report example.com --ports 80 443
"""

from __future__ import annotations

import argparse
import json
import socket
import time
import urllib.error
import urllib.request


def resolve_dns(hostname: str) -> dict:
    """Resolve a hostname to its IPv4 and IPv6 addresses."""
    started = time.perf_counter()
    try:
        records = socket.getaddrinfo(hostname, None)
    except socket.gaierror as error:
        return {"hostname": hostname, "resolved": False, "error": str(error)}

    addresses = sorted({record[4][0] for record in records})
    return {
        "hostname": hostname,
        "resolved": True,
        "addresses": addresses,
        "response_ms": round((time.perf_counter() - started) * 1000, 2),
    }


def check_tcp_port(host: str, port: int, timeout: float = 2.0) -> dict:
    """Check whether one TCP port accepts a connection."""
    if not 1 <= port <= 65535:
        raise ValueError("Port must be between 1 and 65535.")

    started = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            status = "open"
            error = None
    except OSError as exc:
        status = "closed_or_filtered"
        error = str(exc)

    return {
        "host": host,
        "port": port,
        "status": status,
        "response_ms": round((time.perf_counter() - started) * 1000, 2),
        "error": error,
    }


def check_http(url: str, timeout: float = 5.0) -> dict:
    """Check an HTTP/HTTPS endpoint and return its status and response time."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    request = urllib.request.Request(url, headers={"User-Agent": "NetworkDiagnosticToolkit/1.0"})
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return {
                "url": response.geturl(),
                "reachable": True,
                "status_code": response.status,
                "response_ms": round((time.perf_counter() - started) * 1000, 2),
            }
    except urllib.error.HTTPError as error:
        return {
            "url": url,
            "reachable": True,
            "status_code": error.code,
            "response_ms": round((time.perf_counter() - started) * 1000, 2),
        }
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        return {
            "url": url,
            "reachable": False,
            "error": str(error),
            "response_ms": round((time.perf_counter() - started) * 1000, 2),
        }


def build_report(host: str, ports: list[int]) -> dict:
    if len(ports) > 20:
        raise ValueError("For responsible troubleshooting, check at most 20 ports at a time.")
    return {
        "host": host,
        "dns": resolve_dns(host),
        "tcp_ports": [check_tcp_port(host, port) for port in ports],
        "http": check_http(host),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="DNS, TCP port and HTTP diagnostic tool.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    dns_parser = subparsers.add_parser("dns", help="Resolve a hostname")
    dns_parser.add_argument("host")

    port_parser = subparsers.add_parser("port", help="Check one or more TCP ports")
    port_parser.add_argument("host")
    port_parser.add_argument("ports", nargs="+", type=int)

    http_parser = subparsers.add_parser("http", help="Check an HTTP/HTTPS endpoint")
    http_parser.add_argument("url")

    report_parser = subparsers.add_parser("report", help="Run DNS, TCP and HTTP checks together")
    report_parser.add_argument("host")
    report_parser.add_argument("--ports", nargs="*", type=int, default=[80, 443])

    args = parser.parse_args()

    try:
        if args.command == "dns":
            result = resolve_dns(args.host)
        elif args.command == "port":
            if len(args.ports) > 20:
                raise ValueError("For responsible troubleshooting, check at most 20 ports at a time.")
            result = [check_tcp_port(args.host, port) for port in args.ports]
        elif args.command == "http":
            result = check_http(args.url)
        else:
            result = build_report(args.host, args.ports)
    except ValueError as error:
        parser.error(str(error))

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
