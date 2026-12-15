# Security & SDLC guardrails (orchestrator checklist — run before final report)

Check each item against the actual tree; mark PASS / FAIL / N/A with evidence. Any FAIL goes to the report's GAPS section; never silently waive.

## Secrets & config
- [ ] No secrets, tokens, private keys, or passwords in source, tests, docs, or git history of the scaffold (scan for `AKIA`, `-----BEGIN`, `password=`, `secret`, `api_key` assignments).
- [ ] `.env` is gitignored; `.env.example` exists for backend and each mobile app with dummy values.
- [ ] All runtime config via env vars / `--dart-define` / RN config — nothing hardcoded per environment.

## AuthN/AuthZ
- [ ] Mobile apps use OIDC Authorization Code + PKCE; no embedded client secrets.
- [ ] Tokens live only in platform secure storage (Keychain/Keystore / flutter_secure_storage); never AsyncStorage/plain prefs.
- [ ] Backend validates JWT via JWKS; deny-by-default authorization; role checks on protected endpoints.

## Transport & data
- [ ] Release builds use TLS endpoints only; dev HTTP is localhost-only and documented.
- [ ] No PII in logs (grep for email/name/phone in logging calls); request logs carry IDs, not payloads.
- [ ] Parameterized queries only; input validation at API boundary.

## Dependencies & builds
- [ ] Exact pins + committed lockfiles (pubspec.lock, package-lock.json/Podfile.lock, go.sum/requirements lock).
- [ ] No `:latest` image tags; containers run non-root; minimal base images; all images publish to GHCR (ghcr.io) — zero Docker Hub references in CI, compose, or docs.
- [ ] `docker compose config -q` passes; images support linux/amd64 and linux/arm64 (buildx verified or gap recorded).
- [ ] Mobile release build commands verified or toolchain gap explicitly recorded.

## SDLC hygiene
- [ ] README quickstart: one command to boot the full stack locally.
- [ ] BOTH CI pipelines exist and are semantically identical: `.github/workflows/ci.yml` (GitHub Actions) and `.gitea/workflows/ci.yml` (Gitea Actions) — lint + test + build per component; any divergence beyond runner labels is a FAIL.
- [ ] Web app (if in scope): production `vite build` succeeds; per-route `<title>` + Open Graph/Twitter meta present; CSP documented; no `dangerouslySetInnerHTML` without sanitization.
- [ ] K8s delivery (if k8s in scope): Helm chart + helmfile present; validated against a real local k3s/k3d or vcluster cluster (pods Ready + smoke check), or explicitly NOT-RUN with reason — lint alone does not count as validated.
- [ ] Tier-1 quality gates: Schemathesis contract fuzzing ran (or NOT-RUN with reason); one E2E golden-path test per user role exists per frontend layer; both CI pipelines include gitleaks + semgrep + trivy stages.
- [ ] ARCHITECTURE.md records every stack pin + swap mapping; CHANGELOG.md records what this run changed.
- [ ] License file present; third-party licenses acknowledged if the spec requires distribution.
- [ ] Language rule respected: code identifiers in English everywhere; comments/docs in the spec's language (spot-check 2 files per component).
- [ ] i18n complete on every frontend layer: resource files for all five locales (en, pt-BR, de, es, fr) present and key-complete; zero hardcoded user-facing strings (spot-check 2 screens/pages per component); language picker present.
- **Pre-commit hooks:** `.pre-commit-config.yaml` (secrets + format + lint) exists at the project root, installed by the infra agent; CI remains the enforcement layer.
- **Accessibility floor:** WCAG 2.1 AA minimum on every frontend layer — semantic labels, ≥4.5:1 text contrast, focus/screen-reader support, ≥44pt touch targets.
- **ADRs:** shared, hard-to-reverse decisions recorded in `docs/adr/`; never silently reversed.

## Zero-trust posture (binding principles — verify each)
1. **Never trust, always verify:** every request is authenticated and authorized — no "internal network = trusted" assumption, even service-to-service.
2. **Deny by default:** every endpoint requires explicit authz (role/claim check); the gateway rejects unauthenticated calls to protected routes.
3. **Least privilege everywhere:** DB roles scoped per service (app role cannot drop tables); CI tokens minimal-scope; containers non-root; no shared admin credentials.
4. **Micro-segmentation:** services reachable only through declared paths — api behind the gateway (never host-published), DB/cache/storage on the internal network only; Helm charts ship NetworkPolicies restricting pod-to-pod traffic to declared flows.
5. **Identity for machines, not just humans:** service-to-service calls carry identity (OIDC client-credentials token or, when a mesh is pinned, mTLS); no long-lived static internal passwords where a token flow exists.
6. **Encrypt in transit:** TLS at the gateway/ingress in production; plain HTTP only on localhost dev.
7. **Assume breach:** no secrets in code/images (gitleaks enforced), PII excluded from logs and error events, audit trail via WORKLOGs + STATUS.md.
