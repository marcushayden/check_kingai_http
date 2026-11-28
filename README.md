# check_kingai_http

Nagios / Icinga check plugin for the **King AI** web app at
<https://king-ai.net> — a browser-based AI video and image generation service.

The plugin sends one HTTPS request to the site, verifies the HTTP status is `200`
and compares the total response time against WARNING / CRITICAL thresholds.
Python 3 standard library only, so no packages to install on the monitoring host.

## Why

King AI runs entirely in the browser: if the site is slow or returns an error,
the product is unusable for the visitor. This gives a single lightweight service
check that can sit next to the standard `check_http` on the same host.

## Usage

```
check_kingai_http.py [-u url] [-w warn_seconds] [-c crit_seconds] [-t timeout_seconds] [-H host]

  -u  Full URL to request (default: https://king-ai.net/)
  -w  WARNING threshold for total response time, seconds (default: 3.0)
  -c  CRITICAL threshold for total response time, seconds (default: 8.0)
  -t  Request timeout in seconds (default: 15)
  -H  Host name used in the output only (default: taken from the URL)
```

### Exit codes

| Code | Meaning |
|------|---------|
| 0 | OK — HTTP 200 and response time below the WARNING threshold |
| 1 | WARNING — HTTP 200 but response time at or above `-w` |
| 2 | CRITICAL — non-200 status, timeout, or response time at or above `-c` |
| 3 | UNKNOWN — bad arguments |

## Example output

Verified against the live site:

```
$ ./check_kingai_http.py
KINGAI OK - https://king-ai.net/ HTTP 200 in 1.437s | time=1.437s;3.0;8.0;0 http_code=200;;;0

$ ./check_kingai_http.py -w 0.001 -c 0.5
KINGAI CRITICAL - https://king-ai.net/ HTTP 200 but 1.495s >= crit 0.5s | time=1.495s;0.001;0.5;0 http_code=200;;;0

$ ./check_kingai_http.py -w 9 -c 1
KINGAI UNKNOWN - warning threshold must be lower than critical
```

## Nagios configuration

```cfg
define command {
    command_name  check_kingai_http
    command_line  /usr/lib/nagios/plugins/check_kingai_http.py -w 3 -c 8 -t 15
}

define service {
    use                   generic-service
    host_name             monitoring-host
    service_description    King AI web app
    check_command         check_kingai_http
}
```

## Install

```bash
install -m 0755 check_kingai_http.py /usr/lib/nagios/plugins/check_kingai_http.py
```

## License

MIT. Bug reports and patches via GitHub issues.
