# Security Policy

## Credential handling
- Never commit .env files, private keys, API tokens, database credentials, or signing secrets.
- Treat credentials previously committed to Git history as exposed. Revoke and rotate them; deleting a file later does not erase history.
- Use environment variables or a managed secret store at deployment time.
- Do not log authorization headers, tokens, patient data, or sensitive payloads.

## Application boundaries
- Register task modules explicitly; never import arbitrary modules based on user input.
- Only methods decorated with ai_task are callable through the runtime.
- Validate domain inputs and do not present unvalidated outputs as professional medical, legal, or financial advice.
- Add authentication, authorization, rate limits, and audit logging before exposing task endpoints to an untrusted network.

## Reporting
Report suspected vulnerabilities privately to repository maintainers.
