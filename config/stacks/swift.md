## Swift / SwiftUI rules

- `Codable` types must match the backend contract exactly. Don't add a manual `init(from:)` unless the JSON shape genuinely requires it.
- Don't fabricate fields the backend doesn't send. If a field is optional, mark it optional in the model.
- View models hold state and call services. Views render. No network calls inside `View` bodies.
- `@State` is for view-local state. App/module state goes in observable models.
- Don't set fake "saved" / "loading-complete" flags after a service call that swallowed an error. Errors must propagate.
- Concurrency: prefer `async`/`await`. Combine is acceptable where established but don't mix paradigms in one type.
- Force-unwrap (`!`) is forbidden in production paths. Use `guard let` / `if let` and handle the nil case.
- Logging: use `os_log` / `Logger`, not `print`, in shipped code.
- Tests live next to the type they test, in a parallel target. Test names describe user-visible behavior.
