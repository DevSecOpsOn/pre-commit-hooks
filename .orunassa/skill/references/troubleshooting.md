# Troubleshooting playbook — consult BEFORE fix attempt #2

Match your error to a pattern below and apply the known fix. This is cheaper
than debugging from scratch. If no pattern matches after attempt #2, one more
diagnostic attempt is allowed, then report BLOCKED per the iteration cap.

## Flutter / Dart

| Error pattern | Known fix |
|---|---|
| `version solving failed` / pub conflict | Use versions from `references/dependency-pins.md`; never `any`; run `flutter pub get` after editing pubspec, not mid-edit |
| `Gradle task assembleDebug failed` / JVM target mismatch | Set `sourceCompatibility/targetCompatibility 17` and `kotlinOptions.jvmTarget = '17'` in `android/app/build.gradle` |
| `AGP requires Java 17` | Point `org.gradle.java.home` (gradle.properties) at JDK 17 |
| `CocoaPods could not find compatible versions` | `cd ios && pod repo update && pod install --repo-update`; match iOS deployment target to pins file |
| `Sdk not found` / licenses | Record `toolchain-missing` — do NOT install SDKs mid-run |
| `flutter_native_splash` not showing on Android 12+ | Regenerate: `dart run flutter_native_splash:create`; verify `values-night` styles exist |

## React Native / Node

| Error pattern | Known fix |
|---|---|
| Metro `Unable to resolve module` | `npx react-native start --reset-cache`; confirm the package is in package.json, not just imported |
| `npm ERESOLVE` peer conflict | Align to `references/dependency-pins.md`; never `--force`; regenerate package-lock.json from a clean `npm install` |
| Gradle `compileSdkVersion` / SDK 35 missing | Set `compileSdk = 35` in `android/build.gradle` ext block; missing SDK → `toolchain-missing` |
| Pods `New Architecture` flag errors | Align `RCT_NEW_ARCH_ENABLED` between Podfile.properties.json and env; use the pinned RN version's defaults |
| Expo/bare API mismatch (`expo-*` import in bare project) | Use the bare-RN alternative from the brief (e.g. `react-native-keychain`, not `expo-secure-store`) |
| Bootsplash white flash before hide | Call `BootSplash.hide()` only after navigation `onReady` + auth check; see brief §5a |

## Backend — Go

| Error pattern | Known fix |
|---|---|
| `missing go.sum entry` | `go mod tidy` with network, then commit go.sum; offline envs: warm cache first, build `GOPROXY=off` |
| `requires go >= 1.23` | Respect the ceiling in `references/dependency-pins.md`; pick the pinned older version |
| `pq: password authentication failed` in compose | Compose healthcheck dependency: `depends_on: condition: service_healthy`; never retry-loop in app code |
| `migrate: dirty database` | Documented reset: drop schema, re-apply migrations in order; never hand-edit applied migrations |

## Backend — Python

| Error pattern | Known fix |
|---|---|
| `psycopg` build failure | Use `psycopg[binary]` per pins file; never compile from source in CI |
| `pydantic v1/v2` import errors | Pin pydantic 2.x; use `BaseModel.model_validate`, not `.parse_obj` |
| Alembic `Can't locate revision` | `alembic stamp head` once on fresh DBs, then `upgrade head`; keep one migrations branch |

## Docker / compose

| Error pattern | Known fix |
|---|---|
| `no space left on device` | `docker system prune -f` once; record if recurring |
| Image pull rate-limited | Use the pinned image tag; retry once after 60s; then BLOCKED with the registry error |
| `exec format error` (arm64/amd64) | Rebuild with `docker buildx --platform linux/amd64,linux/arm64`; base image must be multi-arch per pins file |
| Port already in use | Change the host port mapping in compose, not the app config |

## OIDC / auth

| Error pattern | Known fix |
|---|---|
| `invalid_client` on token exchange | PKCE flow must NOT send a client secret; verify redirect URI matches exactly (scheme, host, path) |
| `jwks fetch failed` | Issuer URL must be reachable from the BACKEND container (compose network), not just from the host |
| Mobile redirect never returns | Custom URL scheme registered in AndroidManifest/Info.plist must equal the configured redirect scheme |


## Integration-error patterns (accumulated — consult BEFORE fix attempt #2)

- **Fix applied but behavior unchanged** → orphan process serving a stale
  build (e.g. old uvicorn still bound to the port). `pkill -f <proc>` (beware
  self-match killing your own shell), restart, then compare `/healthz`
  gitSha with the edited code before concluding anything.
- **Frontend breaks on null vs missing optional fields** → contract rule is
  omit-when-absent: backend serializers must DROP None values, never emit
  null for optional fields; error envelope omits `details` when empty.
- **405 responses without Allow header / Allow mismatches** → declare
  explicit methods per route; order routes static-before-param to avoid
  path-param shadowing (e.g. `/friends/locations` before
  `/friends/{friendshipId}`).
- **500 on fuzzed request bodies** → sanitize exception payloads before
  json-encoding (bytes/ValueError objects in validation errors → str()).
- **Toolchain absent (Flutter SDK, Docker, Xcode)** → record NOT-RUN upfront
  in STATUS.md Remaining at preflight, never as a surprise at M4.
- **Overflow on extreme numeric input (e.g. 1e308 coordinates)** → avoid
  squaring large floats in Python (use math.hypot); validate ranges at the
  schema boundary.
