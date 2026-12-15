# syntax=docker/dockerfile:1.7
# Build from the unpacked skill root: docker build -f assets/repair-runtime/Dockerfile .
FROM node:22.19.0-bookworm-slim AS node_toolchain
FROM python:3.12-bookworm AS runtime
COPY --from=node_toolchain /usr/local/ /usr/local/

ARG TARGETARCH
ARG KIMI_CODE_VERSION=2.9.1
ARG OPENHANDS_VERSION=1.66.0
ARG GO_VERSION=1.27.4
ARG DOCKER_CLI_VERSION=29.10.1
ARG DOCKER_COMPOSE_VERSION=5.8.1
ARG KUBECTL_VERSION=1.37.3
ARG HELM_VERSION=4.3.3
ARG HELMFILE_VERSION=1.8.7

ENV DEBIAN_FRONTEND=noninteractive \
    PATH=/opt/venv/bin:/usr/local/go/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    HOME=/home/agent KIMI_CODE_HOME=/home/agent/.kimi-code \
    REPAIR_WORKSPACES=/workspaces REPAIR_STATE=/var/lib/orunassa \
    PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FLUTTER_SUPPRESS_ANALYTICS=true

RUN apt-get update && apt-get install -y --no-install-recommends \
      bash ca-certificates curl git git-lfs gh openssh-client tini jq unzip zip xz-utils \
      build-essential pkg-config python3-venv less procps \
    && rm -rf /var/lib/apt/lists/* \
    && npm install -g "@moonshot-ai/kimi-code@${KIMI_CODE_VERSION}" && npm cache clean --force \
    && corepack disable \
    && python3 -m venv /opt/venv \
    && pip install --no-cache-dir \
      "openhands-sdk==${OPENHANDS_VERSION}" "openhands-tools==${OPENHANDS_VERSION}" \
      "openhands-workspace==${OPENHANDS_VERSION}"

RUN set -eux; \
    case "${TARGETARCH}" in amd64) go_arch=amd64; docker_arch=x86_64 ;; \
      arm64) go_arch=arm64; docker_arch=aarch64 ;; *) exit 1 ;; esac; \
    curl --proto '=https' --tlsv1.2 -fL --retry 4 \
      "https://go.dev/dl/go${GO_VERSION}.linux-${go_arch}.tar.gz" -o /tmp/go.tgz; \
    tar -xzf /tmp/go.tgz -C /usr/local; rm /tmp/go.tgz; \
    curl --proto '=https' --tlsv1.2 -fL --retry 4 \
      "https://download.docker.com/linux/static/stable/${docker_arch}/docker-${DOCKER_CLI_VERSION}.tgz" -o /tmp/docker.tgz; \
    tar -xzf /tmp/docker.tgz -C /tmp; install -m0755 /tmp/docker/docker /usr/local/bin/docker; \
    mkdir -p /usr/local/lib/docker/cli-plugins; \
    curl -fL --retry 4 "https://github.com/docker/compose/releases/download/v${DOCKER_COMPOSE_VERSION}/docker-compose-linux-${docker_arch}" \
      -o /usr/local/lib/docker/cli-plugins/docker-compose; chmod 0755 /usr/local/lib/docker/cli-plugins/docker-compose; \
    curl -fL --retry 4 "https://dl.k8s.io/release/v${KUBECTL_VERSION}/bin/linux/${go_arch}/kubectl" -o /usr/local/bin/kubectl; \
    chmod 0755 /usr/local/bin/kubectl; \
    curl -fL --retry 4 "https://get.helm.sh/helm-v${HELM_VERSION}-linux-${go_arch}.tar.gz" -o /tmp/helm.tgz; \
    tar -xzf /tmp/helm.tgz -C /tmp; install -m0755 "/tmp/linux-${go_arch}/helm" /usr/local/bin/helm; \
    curl -fL --retry 4 "https://github.com/helmfile/helmfile/releases/download/v${HELMFILE_VERSION}/helmfile_${HELMFILE_VERSION}_linux_${go_arch}.tar.gz" -o /tmp/helmfile.tgz; \
    tar -xzf /tmp/helmfile.tgz -C /tmp helmfile; install -m0755 /tmp/helmfile /usr/local/bin/helmfile; \
    rm -rf /tmp/docker /tmp/docker.tgz /tmp/helm.tgz /tmp/helmfile.tgz "/tmp/linux-${go_arch}"

RUN groupadd --gid 10001 agent && useradd --uid 10001 --gid agent -m -s /bin/bash agent \
    && mkdir -p /opt/repair /opt/orunassa-agent-swarm /workspaces /var/lib/orunassa \
    && chown -R agent:agent /workspaces /var/lib/orunassa /home/agent /opt/venv
COPY SKILL.md VERSION /opt/orunassa-agent-swarm/
COPY scripts/ /opt/orunassa-agent-swarm/scripts/
COPY references/ /opt/orunassa-agent-swarm/references/
COPY assets/repair-runtime/*.py /opt/repair/
COPY --chmod=0755 assets/repair-runtime/entrypoint.sh /usr/local/bin/orunassa-repair-entrypoint
RUN chmod -R a-w /opt/orunassa-agent-swarm && chmod -R a-w /opt/repair
USER agent
WORKDIR /workspaces
VOLUME ["/home/agent", "/workspaces", "/var/lib/orunassa"]
STOPSIGNAL SIGTERM
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/orunassa-repair-entrypoint"]
CMD ["repaird"]

FROM runtime AS full
USER root
ARG FLUTTER_VERSION=3.50.1
ARG ANDROID_CMDLINE_TOOLS_VERSION=16111833
ENV FLUTTER_ROOT=/opt/flutter ANDROID_HOME=/opt/android-sdk ANDROID_SDK_ROOT=/opt/android-sdk \
    CHROME_EXECUTABLE=/usr/bin/chromium \
    PATH=/opt/venv/bin:/opt/flutter/bin:/opt/android-sdk/cmdline-tools/latest/bin:/opt/android-sdk/platform-tools:/usr/local/go/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
RUN test "${TARGETARCH}" = "amd64" || { echo "full requires linux/amd64"; exit 1; } \
    && apt-get update && apt-get install -y --no-install-recommends \
      openjdk-17-jdk-headless clang cmake ninja-build libgtk-3-dev liblzma-dev chromium \
    && rm -rf /var/lib/apt/lists/* \
    && curl -fL --retry 4 "https://storage.googleapis.com/flutter_infra_release/releases/stable/linux/flutter_linux_${FLUTTER_VERSION}-stable.tar.xz" -o /tmp/flutter.tar.xz \
    && tar -xJf /tmp/flutter.tar.xz -C /opt && rm /tmp/flutter.tar.xz \
    && git config --system --add safe.directory /opt/flutter \
    && mkdir -p /opt/android-sdk/cmdline-tools \
    && curl -fL --retry 4 "https://dl.google.com/android/repository/commandlinetools-linux-${ANDROID_CMDLINE_TOOLS_VERSION}_latest.zip" -o /tmp/android.zip \
    && unzip -q /tmp/android.zip -d /tmp/android \
    && mv /tmp/android/cmdline-tools /opt/android-sdk/cmdline-tools/latest \
    && yes | sdkmanager --licenses >/dev/null \
    && sdkmanager platform-tools "platforms;android-36" "build-tools;36.0.0" \
    && flutter config --no-analytics && flutter precache --android --web --linux \
    && rm -rf /tmp/android /tmp/android.zip && chown -R agent:agent /opt/flutter /opt/android-sdk /home/agent
USER agent
WORKDIR /workspaces
