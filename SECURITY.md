# Security policy

## Scope

SpotLightGuard is an evaluation tool. It does not provide a security guarantee, sandbox a model, or prevent prompt injection in an application. Its test payloads are intended for authorized testing of local or explicitly approved endpoints.

## Reporting a vulnerability

Please do not publish credentials, private data, or an actionable vulnerability in a public issue. Contact the maintainers privately through the security reporting feature on the repository's GitHub page. Include affected version, impact, and safe reproduction details. If private reporting is unavailable, open a minimal issue asking for a secure contact route without including exploit details.

## Handling guidance

- Use only endpoints you own or have permission to test.
- Keep API keys out of source control and reports.
- Review model/provider data retention terms before sending prompts to a remote endpoint.
- Treat generated reports and model responses as potentially sensitive.
