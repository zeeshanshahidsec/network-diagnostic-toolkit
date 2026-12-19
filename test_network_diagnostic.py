import socket
import unittest

from network_diagnostic import check_tcp_port, resolve_dns


class NetworkDiagnosticTests(unittest.TestCase):
    def test_localhost_resolves(self):
        result = resolve_dns("localhost")
        self.assertTrue(result["resolved"])
        self.assertTrue(result["addresses"])

    def test_open_local_port(self):
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]
        try:
            result = check_tcp_port("127.0.0.1", port)
            self.assertEqual(result["status"], "open")
        finally:
            server.close()

    def test_invalid_port(self):
        with self.assertRaises(ValueError):
            check_tcp_port("127.0.0.1", 70000)


if __name__ == "__main__":
    unittest.main()
