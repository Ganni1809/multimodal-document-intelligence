# Security guidance

This is a local reference implementation, not a production security boundary. Run only on localhost or behind a trusted authenticated reverse proxy. Set distinct random bearer and analyst tokens (at least 32 characters) in the environment; analyst-only actions fail closed without a valid token. API authentication is optional for local demos and required for shared deployments. Configure trusted host names explicitly for your deployment. Never commit tokens or customer data.

Controls: bounded JSON body including streamed requests; media type and encoding validation; trusted hosts; no-store and anti-sniff response headers; sanitized schema errors; optional API authentication; restricted container privileges, memory, CPU and concurrency. Rate limits, distributed identity, TLS at the proxy, encrypted storage, security monitoring, isolated untrusted file parsing and a credential manager remain deployment responsibilities.

To report a vulnerability, use GitHub's private vulnerability reporting when enabled, rather than posting secrets or exploit details publicly. No guarantee of exhaustive coverage is made.

Run the test suite and the security workflow. Dependency scans assess known advisories at scan time; green results do not rule out unknown flaws.
