// k6 smoke — minimal load check against the golden path. Run after smoke.sh:
//   k6 run scripts/k6-smoke.js   (BASE_URL env overrides the default)
// Gate: p95 < 800ms, error rate < 1%. This is a SMOKE, not a load test —
// it catches "falls over immediately" regressions in CI.
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  vus: 5,
  duration: '30s',
  thresholds: {
    http_req_duration: ['p(95)<800'],
    http_req_failed: ['rate<0.01'],
  },
};

const BASE = __ENV.BASE_URL || 'http://localhost:8080';

export default function () {
  const health = http.get(`${BASE}/healthz`);
  check(health, { 'healthz 200': (r) => r.status === 200 });

  const ready = http.get(`${BASE}/readyz`);
  check(ready, { 'readyz 200': (r) => r.status === 200 });

  // Agents may append golden-path requests here (public, idempotent GETs only
  // unless the endpoint is explicitly safe to repeat).
  // --- BEGIN agent extensions ---

  // --- END agent extensions ---

  sleep(1);
}
