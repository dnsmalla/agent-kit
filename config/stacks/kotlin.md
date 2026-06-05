## Kotlin / Android / Jetpack Compose rules

- Composables: small, single-responsibility, hoisted state. No `viewModel()` deep in a leaf.
- Coroutines: launch in the right scope. `viewModelScope` for VM work, `lifecycleScope` for UI-tied tasks. No `GlobalScope` in production.
- Cancellation safety: long operations must cooperate with cancellation (`yield()` / suspending IO).
- Use Material design tokens (typography, color, spacing) — no raw `Color(0xFF...)` in feature code.
- Data classes for DTOs from the backend. The fields and types must match the contract; no silent renaming.
- Errors propagate through `Result` or sealed classes. Don't `try { } catch (e: Exception) { Log.e(...) }` and continue with a default value.
- Logging: `Timber` (or the project's logger), not `Log.d` / `println`.
- DI scopes match lifecycle. Don't inject application-scoped singletons where activity/fragment-scoped is correct.
- Tests: prefer JUnit + Compose UI tests. Name tests by behavior.
