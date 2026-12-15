# Dependency pins — known-good version sets (BINDING)

Agents MUST use these exact versions unless ARCHITECTURE.md pins a newer
known-good set. Choosing versions ad hoc is the #1 cause of first-try build
failure. When a pin below conflicts with a hard requirement, record the
deviation + reason in the agent report — never silently upgrade.

## Flutter (stable channel)

- Flutter SDK: 3.35.x / Dart 3.9.x (verify with `flutter --version`; if the
  environment has a different stable, use it and record the deviation)
- Core: `flutter_riverpod: ^2.6.1`, `go_router: ^16.2.0`, `dio: ^5.9.0`,
  `flutter_appauth: ^10.0.1`, `flutter_secure_storage: ^9.2.4`,
  `flutter_native_splash: ^2.4.6`, `drift: ^2.28.1` (if local DB),
  `flagsmith: ^5.0.0` (mandatory), `intl: any` (pin via flutter pub)
- Dev: `flutter_test` (sdk), `flutter_lints: ^6.0.0`
- Android: Gradle 8.9+, AGP 8.7.x, Kotlin 2.1.x, `compileSdk 35`, JDK 17
- iOS: deployment target 15.6+; commit `Podfile.lock`

## React Native (bare) / Expo

- RN bare: `react-native: 0.81.x`, `react: 19.1.x`, Node 22 LTS, JDK 17,
  Xcode 16+ (iOS), Android SDK 35
- Expo (if spec allows): **SDK 57 minimum** (`expo: ~57.0.0` or above — never
  below 57.0.x) — aligned RN version comes from the Expo SDK; never mix
  bare-RN pins into an Expo project. Expo-aligned packages (splash-screen,
  auth-session, secure-store, constants) MUST be installed via
  `npx expo install <pkg>` so versions match the SDK — do not hand-pin them
- Core: `@react-navigation/native: ^7.1.0`, `@tanstack/react-query: ^5.85.0`,
  `zustand: ^5.0.8`, `react-native-bootsplash: ^6.3.0` (bare) /
  `expo-splash-screen` (Expo, SDK-aligned), `expo-secure-store` / bare
  `react-native-keychain: ^10.0.0`, `react-native-app-auth: ^8.0.3` (bare) /
  `expo-auth-session` (Expo, SDK-aligned), `flagsmith: ^9.0.0` (mandatory)
- Dev: `typescript: ~5.9.2`, `jest: ^29.7.0`, `eslint: ^9.0.0`
- ALWAYS commit `package-lock.json` (npm) — never yarn/pnpm mixing

## Backend — Go

- Go 1.22.x toolchain (1.23+ images acceptable if the env provides them)
- Known ceilings (proven): `chi: v5.2.3`, `lib/pq: v1.12.3` or `pgx: v5.7.5`,
  `golang.org/x/net: v0.35.0`, `google.golang.org/grpc: v1.71.3`,
  `protobuf: v1.36.7`, OTel `v1.35.0`, `flagsmith-go-client: v4.x`
- `go.mod`: `go 1.22` directive; commit `go.sum`; GOPROXY-off builds must work
  from a warm module cache

## Backend — Python (FastAPI)

- Python 3.12, `fastapi: 0.118.x`, `uvicorn: 0.37.x`, `sqlalchemy: 2.0.x`,
  `alembic: 1.16.x`, `psycopg[binary]: 3.2.x`, `pydantic: 2.11.x`,
  `pyjwt: 2.10.x`, `httpx: 0.28.x`, `flagsmith: 3.x`, `pytest: 8.x`,
  `ruff: 0.13.x`
- Pin with hashes: `pip-compile` output or `requirements.txt` with `==`

## Infrastructure images (docker-compose / Dockerfiles)

- `postgres:16-alpine`, `redis:7-alpine`, `minio/minio:RELEASE.2025-09-07*`
  (pin a dated release, never latest), `quay.io/keycloak/keycloak:26.3`,
  `gitea/gitea:1.24`, `flagsmith/flagsmith:2.195` (only when the user explicitly pins self-hosted Flagsmith)
- Base images: `node:22-alpine`, `golang:1.23-alpine`, `python:3.12-alpine`,
  `alpine:3.24` — all multi-arch (amd64+arm64); containers run non-root

## Maintenance

- This file is a snapshot of a known-good set; the orchestrator may refresh it
  when the user explicitly provides newer proven versions. Undated "latest"
  is forbidden everywhere.
