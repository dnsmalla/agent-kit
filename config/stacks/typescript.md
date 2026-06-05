## TypeScript / Next.js rules

- `strict: true` in `tsconfig.json`. No `any` without an explanatory comment.
- Use `unknown` + narrowing instead of `any` for incoming JSON / external data.
- Prefer `async`/`await` over raw `.then()` chains. Don't mix the two styles in one function.
- Errors thrown across boundaries must extend `Error`. Don't throw plain objects.
- Narrow errors at catch sites: `if (err instanceof FooError) ...`. Don't `catch (e: any)` and read `.message` blindly.
- React/Next: avoid `useEffect` for things that aren't side effects. Computed values go in render or `useMemo`.
- Server actions / route handlers: validate input at the boundary; assume internal callers passed the right type.
- No `console.log` in committed code (except dev-only flagged paths).
- Imports: absolute paths via the project's path alias when configured; relative imports only for siblings.
