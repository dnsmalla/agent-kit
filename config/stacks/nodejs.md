## Node.js backend rules

- Service / route layer: validate input (zod / joi / equivalent). Inside the service, trust the validated type.
- Error responses must match the API contract. Don't return `{ error: "Internal Error" }` when the contract specifies a structured shape.
- No `console.log` in committed code. Use the project's logger (winston / pino / equivalent).
- Async functions: never forget to `await` a promise. `no-floating-promises` should be on.
- Database access goes through the repository / data layer; routes don't call ORMs directly.
- Configuration via env vars; never hardcode secrets, URLs, or feature flags.
- Errors thrown to the route layer must be classified (4xx vs 5xx). Use typed error classes, not strings.
- Background jobs / cron tasks: idempotent, with clear retry semantics. Log start + end + outcome.
- Tests: integration over unit for services that hit the DB; use a real test DB, not mocks of the ORM.
