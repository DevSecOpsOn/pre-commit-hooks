#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
mode="${1:-repaird}"
if (( $# > 0 )); then shift; fi
mkdir -p /workspaces /var/lib/orunassa /home/agent/.kimi-code/skills
skill_target=/home/agent/.kimi-code/skills/orunassa-agent-swarm
if [[ -d "$skill_target" ]]; then chmod -R u+w "$skill_target" 2>/dev/null || true; rm -rf "$skill_target"; fi
cp -a /opt/orunassa-agent-swarm "$skill_target"
case "$mode" in
  repaird)
    if [[ -n "${GH_TOKEN:-}" ]]; then gh auth setup-git >/dev/null; fi
    exec python /opt/repair/repaird.py "$@"
    ;;
  cli)
    if [[ -n "${GH_TOKEN:-}" ]]; then gh auth setup-git >/dev/null; fi
    exec python /opt/repair/repair_controller.py "$@"
    ;;
  verify)
    exec python /opt/repair/verify_repo.py "$@"
    ;;
  automation)
    if [[ -n "${GH_TOKEN:-}" ]]; then gh auth setup-git >/dev/null; fi
    exec python /opt/repair/automation_trigger.py "$@"
    ;;
  shell)
    exec bash -l
    ;;
  *) echo "Use repaird, cli, verify, automation, or shell; OpenHands Agent Server is external" >&2; exit 64 ;;
esac
