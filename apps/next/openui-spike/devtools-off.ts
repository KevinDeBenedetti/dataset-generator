// PROTOTYPE (#426): imported before @openuidev/react-lang. In development
// react-lang auto-mounts its Inspect widget, a script it fetches from
// cdn.jsdelivr.net at the floating `@0` tag; this flag is the guard it checks
// (dist/index.mjs, src/devtoolsBootstrap.ts), so it never loads.
;(globalThis as Record<symbol, unknown>)[Symbol.for('openui.devtools.autoMount')] = true
