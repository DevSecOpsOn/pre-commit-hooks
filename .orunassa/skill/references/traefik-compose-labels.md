# Traefik Compose labels (binding when Traefik exposes a service)

Use this pattern for EVERY web-accessible Compose service exposed through an
existing Traefik instance (always in shared-host mode, and in any other mode
where `ARCHITECTURE.md` pins Traefik). Internal-only services do not receive
public Traefik labels. Never deploy or reconfigure Traefik itself.

AUTOMATICALLY replace every `replace_me` with the actual Compose service key and
every `my_port` with that service's INTERNAL container port as a quoted number
while generating the file — these substitutions are the DevOps agent's job,
never a manual user task. Do not use the host port or add a host-port mapping.
Preserve the quoted values,
entrypoints, `Host()` backticks, Autoxpose/Sablier settings, and BOTH label
sections. The anchor names must match their aliases exactly.

```yaml
x-traefik-labels: &traefik-labels-server
  traefik.enable: "true"
  traefik.http.routers.server.entrypoints: "web,websecure"
  traefik.http.routers.server.rule: "Host(`server.docker.local`)"
  traefik.http.services.server.loadbalancer.server.port: "8080"
  traefik.consulcatalog.connect: "false"

x-traefik-deploy-labels: &traefik-deploy-labels-server
  <<: *traefik-labels-server

services:
  server:
    image: ghcr.io/example/server:1.0.0
    networks:
      - compose2swarm
    labels:
      <<: *traefik-labels-server
      autoxpose.enable: "auto"
      sablier.enable: "true"
    deploy:
      replicas: 1
      mode: replicated
      endpoint_mode: vip
      update_config:
        parallelism: 1
        delay: 10s
      restart_policy:
        condition: any
        delay: 5s
        window: 120s
      resources:
        limits:
          memory: 1G
      labels:
        <<: *traefik-deploy-labels-server
        sablier.enable: "false"
        sablier.group: "cicd"
    logging:
      driver: "json-file"
      options:
        max-size: "200k"
        max-file: "10"

networks:
  compose2swarm:
    external: true
```

For a service named `billing-api` listening internally on `3000`, use
`billing-api` in all three Traefik router/service keys,
``Host(`billing-api.docker.local`)``, and port `"3000"`; also rename the anchors
and aliases consistently (for example, `&traefik-labels-billing-api` and
`*traefik-labels-billing-api`). Each service needs its own anchor pair so a later
merge cannot overwrite another service's labels.

## Required verification

- Run `docker compose config -q` and inspect the fully resolved
  `docker compose config` output. YAML merge keys are not enough by themselves:
  both runtime and deploy labels must resolve with the expected values.
- Reject any remaining `replace_me`, `my_port`, unresolved `<<:`/anchor alias,
  duplicate router/service key, incorrect internal port, or missing label block.
- Confirm `traefik.enable`, both entrypoints, exact Host rule,
  `traefik.consulcatalog.connect=false`, `autoxpose.enable=auto`, container
  `sablier.enable=true`, deploy `sablier.enable=false`, and
  deploy `sablier.group=cicd`.
- Confirm EVERY service has the exact deployment policy shown above: one
  replica, replicated mode, vip endpoint, update parallelism/delay `1`/`10s`,
  restart condition/delay/window `any`/`5s`/`120s`, and memory limit `1G`.
  Preserve `deploy.labels`. Confirm SERVICE-LEVEL `json-file` logging with
  `max-size: "200k"` and `max-file: "10"`; logging under `deploy` is invalid.
- In shared-host mode, confirm the external `compose2swarm` network and no
  published service ports. Do not validate by changing the running Traefik or
  shared containers; only curl the service through Traefik when authorized.
