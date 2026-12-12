# Web target

When web is selected, declare it with `target --name web` and run the same business core in Wasm. Keep TypeScript responsible for rendering, binding and effects. If the module exceeds budget, measure dependencies and discuss the trade-off before changing architecture. Never silently fork business or navigation logic into TypeScript.

For [Rust](core-and-contract.md#rust-core), build the shared crate for Wasm with the project’s pinned bindings. Test the release module from JavaScript, including effect completion and disposal, then run a browser journey. Skip the Swift build and mapping sections. Continue at [platform adapters](#platform-adapters-on-the-web).

## Swift to Wasm with BridgeJS

Generate the TypeScript API with JavaScriptKit’s experimental BridgeJS plugin. Pin its version and prove a browser journey before widening. The following observations apply to Swift only.

The facts below were observed with Swift 6.4.2, its matching `wasm` Swift SDK and JavaScriptKit 0.63.0, running the generated module in Node. Recheck them against the versions the project pins. A browser run, the embedded Swift SDK and `swift package js test` were not exercised.

The Swift-specific instructions below assume a Foundation-free core. Keep browser APIs and JavaScriptKit in the façade.

## Keep the core free of the bridge

- Add a façade target, such as `AppWeb`, that depends on the core and on JavaScriptKit. It is the only target that imports JavaScriptKit or uses `@JS`. The core must keep building and testing on the host with `swift test`.
- The façade declares its own `@JS` types and maps them to and from core types, the same role the SwiftJava façade has on Android. Derive both façades from the same core types so an action added to the core fails to compile in each façade until it is mapped.
- Fix portability in the core's source behind `#if canImport(...)`, not in a per-target staging copy; each staging patch is a fork every new target rediscovers.
- The façade is an executable target with the `BridgeJS` plugin and the `Extern` experimental feature enabled. Its `main.swift` installs the event loop executor: `JavaScriptEventLoop.installGlobalExecutor()`.

## Build and consume

- Build with `swift package --swift-sdk <wasm-sdk-id> js --use-cdn`. Add `-c release` for a shippable module. Output goes to `.build/plugins/PackageToJS/outputs/Package/` unless `--output` is given.
- The typed surface is `bridge-js.d.ts`. `index.d.ts` declares only `init`.
- In Node: `const { exports } = await instantiate(await defaultNodeSetup())`, importing `instantiate` from `instantiate.js` and `defaultNodeSetup` from `platforms/node.js`. Run `npm install --ignore-scripts` in the output directory first; the Node setup needs `@bjorn3/browser_wasi_shim` even with `--use-cdn`.
- Run headless façade tests in Node before any browser journey. They are fast and catch mapping errors.

## How Swift types arrive in TypeScript

- `Int64` is `bigint`. Values above 2^53 round-trip. Callers write `7n`, and JSON encoding of a snapshot needs an explicit conversion.
- A `String` raw-value enum is a union of string literals.
- An enum with associated values is a discriminated union with labelled payload fields, such as `{ tag: Tag.Rename; recordID: string; title: string; expectedLocalRevision: bigint }`.
- A `@JS struct` is an interface and crosses by value.
- A `@JS protocol` is an interface that TypeScript implements. Use it for platform ports and observers. `async throws(JSException)` becomes a `Promise`.
- A `@JS class` has `new(...)` and `release()`. The web host must call `release()` when it discards a session.

## Rules that the generated glue enforces

- Put mapping initialisers for a `@JS struct` in an extension. A custom `init` in the struct body removes the memberwise initialiser that the generated glue calls, and the build fails.
- Dispatch synchronously. An `async` `@JS` method does not start in the caller's turn, so pending state is not visible when the call returns. Expose `send(action:)` that runs the core decision synchronously and returns a typed accepted or rejected result, publish later changes through a `@JS protocol` observer, and run effects in a `Task`.
- Do not mark a `@JS class` `@MainActor`; the generated glue fails with isolation conformance errors. Use `@JS final class …: @unchecked Sendable` and state the justification beside it: `wasm32-wasip1` is single-threaded and every job runs on the JavaScript event loop. Revisit this when threads are enabled.
- Catch a throwing TypeScript port in the façade and map it to the core's typed failure. Rejections cross as values, never as exceptions, and leave state unchanged.

## Platform adapters on the web

Persistence, network, credentials and scheduling stay host adapters, as on the native apps: implement the façade's port protocols in TypeScript over IndexedDB, `fetch` and the browser's storage and lifecycle events. Apply the same repository contract and sync policy as the native stores. A tab can be discarded at any time, so durable queued writes must be committed before the UI reports them saved.

## Size and build time

One small Swift core with one feature measured about 4.0 MB in release with `wasm-opt` (1.4 MB gzipped) and 9.5 MB without it. A first release build took over five minutes on four cores; an incremental debug build took about ten seconds. Measure the project's own module, set a size budget with the user, and serve the module compressed. For Swift, install binaryen so the plugin can run `wasm-opt`.

## Shared journeys

Use [Python to drive the shared e2e run](visual-journeys.md). Capture the real browser viewport with `app.screenshot` after each checkpoint assertion, including on success. Share the web journey files with any selected native apps. The `web()` engine from `@e2e-dev/web` sits in the same `targets` array as the mobile targets. Observed with `e2e` 0.22.0 and `@e2e-dev/web` 0.15.4 in headless Chromium against a served production build, through a viewport change from 390 to 900 CSS px and back; check the installed `e2e guide setup` for other versions.

- Install the web engine at the version `e2e` pins for its siblings, in `node_modules/e2e/dist/cli/init/sibling-versions.json`. A newer engine can declare a peer range the installed `e2e` does not meet.
- Every test file is collected for every target. Scope mobile-only tests with `platforms: ['ios', 'android']` before the first web run.
- `url: 'http://127.0.0.1:0'` with `{port}` in the start command's arguments lets the engine choose a free port.

Give web elements the same identifiers as the native targets, as `data-testid` or accessible names, and list them on the work item with `--ui-id`.

## What to verify before claiming the web target

- `web:unit`: the façade's Node tests pass against the release module.
- `web:journey`: the shared journey passes in a real browser against the built app.
- The core's host tests still pass and the other selected targets' checks are rerun, because the core's sources are inputs to every target.
