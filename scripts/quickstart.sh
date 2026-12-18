#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="013"
SKILL_SLUG="web-auth-session-cookie-flows"
REPO_URL="https://github.com/vbc-official/web-auth-session-cookie-flows.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "App Topology" "SPA + separate API domain, same-origin BFF/Next.js proxy, or multi-subdomain architecture."
  printf '  - %s: %s\n' "Identity Provider / Auth Spec" "OAuth2/OIDC provider (Auth0, Cognito, Clerk, Supabase, custom) and token/cookie endpoints."
  printf '  - %s: %s\n' "CORS & Cookie Constraints" "Same-site vs. cross-site origin setup, subdomain sharing, and HTTPS requirements."
  printf '  - %s: %s\n' "Route Protection Needs" "Public vs. authenticated routes, role-based UI gating, and post-login redirect behavior."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Cookie/BFF or PKCE authentication flow implementation."
  printf '%s\n' "2. [ ] Single-flight 401 refresh interceptor with clean logout fallback."
  printf '%s\n' "3. [ ] Open-redirect-safe `returnTo` validator and `state` CSRF check."
  printf '%s\n' "4. [ ] Verified zero token persistence in `localStorage` and multi-tab logout sync."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
