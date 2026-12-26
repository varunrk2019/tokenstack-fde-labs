# Lab 13 bugs, explained

**b1_ownership.** Any customer could ask about any order and the model would read it out. Authorisation belongs in code, before the model sees anything: keep only orders whose owner is the signed-in customer. And take that customer id from the login token (exercise 2), not from the request body.

**b2_ready.** Swallowing the error made /readyz always say ready, so the load balancer keeps sending traffic to an instance that can't reach its model. Readiness must fail when a hard dependency is down; liveness (/healthz) stays simple so the process isn't restarted for someone else's outage.

**b3_startup_log.** The full API key went to the logs, and logs are copied to many systems and kept for months. Mask secrets everywhere they could be printed, and prefer not printing them at all.

**b4_dockerfile.** Three problems: `python:latest` changes under you, the process runs as root, and the API key is baked into the image, where anyone who can pull it can read it. Pin the base, add a non-root user, and pass secrets at run time from a secret store.
