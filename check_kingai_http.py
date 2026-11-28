#!/usr/bin/env python3
"""
check_kingai_http - Nagios / Icinga check plugin for the King AI web app.

Requests https://king-ai.net, verifies the HTTP status is 200 and compares the
total response time against WARNING / CRITICAL thresholds.
Follows the monitoring-plugins conventions for output and exit codes:

    0 OK | 1 WARNING | 2 CRITICAL | 3 UNKNOWN

Only the Python 3 standard library is required.
"""

import argparse
import sys
import time
import urllib.error
import urllib.request

OK, WARNING, CRITICAL, UNKNOWN = 0, 1, 2, 3
DEFAULT_URL = "https://king-ai.net/"
DEFAULT_WARN = 3.0
DEFAULT_CRIT = 8.0
DEFAULT_TIMEOUT = 15.0
USER_AGENT = "check_kingai_http/1.0 (Nagios plugin)"


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Check that the King AI web app answers with HTTP 200 and a sane response time."
    )
    parser.add_argument("-u", "--url", default=DEFAULT_URL,
                        help="full URL to request (default: %(default)s)")
    parser.add_argument("-w", "--warning", type=float, default=DEFAULT_WARN,
                        help="WARNING threshold for total response time in seconds (default: %(default)s)")
    parser.add_argument("-c", "--critical", type=float, default=DEFAULT_CRIT,
                        help="CRITICAL threshold for total response time in seconds (default: %(default)s)")
    parser.add_argument("-t", "--timeout", type=float, default=DEFAULT_TIMEOUT,
                        help="request timeout in seconds (default: %(default)s)")
    parser.add_argument("-H", "--host", dest="host", default=None,
                        help="host name, used only in the output (default: taken from the URL)")
    return parser.parse_args(argv)


def perfdata(elapsed, warn, crit, status):
    return "time={:.3f}s;{};{};0 http_code={};;;0".format(elapsed, warn, crit, status)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    if args.warning >= args.critical:
        print("KINGAI UNKNOWN - warning threshold must be lower than critical")
        return UNKNOWN

    label = args.host or args.url
    request = urllib.request.Request(args.url, headers={"User-Agent": USER_AGENT})
    started = time.time()

    try:
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            code = response.status
            response.read(1024)  # touch the body so the timing includes transfer
            elapsed = time.time() - started
    except urllib.error.HTTPError as exc:
        elapsed = time.time() - started
        perf = perfdata(elapsed, args.warning, args.critical, exc.code)
        print("KINGAI CRITICAL - {} returned HTTP {} in {:.3f}s | {}".format(
            args.url, exc.code, elapsed, perf))
        return CRITICAL
    except Exception as exc:  # timeouts, DNS, TLS, connection resets
        elapsed = time.time() - started
        print("KINGAI CRITICAL - {} not reachable after {:.3f}s ({})".format(
            args.url, elapsed, exc.__class__.__name__))
        return CRITICAL

    perf = perfdata(elapsed, args.warning, args.critical, code)

    if code != 200:
        print("KINGAI CRITICAL - {} returned HTTP {} in {:.3f}s | {}".format(
            args.url, code, elapsed, perf))
        return CRITICAL

    if elapsed >= args.critical:
        print("KINGAI CRITICAL - {} HTTP 200 but {:.3f}s >= crit {}s | {}".format(
            args.url, elapsed, args.critical, perf))
        return CRITICAL

    if elapsed >= args.warning:
        print("KINGAI WARNING - {} HTTP 200 but {:.3f}s >= warn {}s | {}".format(
            args.url, elapsed, args.warning, perf))
        return WARNING

    print("KINGAI OK - {} HTTP 200 in {:.3f}s | {}".format(args.url, elapsed, perf))
    return OK


if __name__ == "__main__":
    sys.exit(main())
