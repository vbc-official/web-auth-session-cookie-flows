#!/usr/bin/env python3
"""Python runner and input validator for web-auth-session-cookie-flows."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "013",
  "slug": "web-auth-session-cookie-flows",
  "title": "Secure Frontend Auth Flows with HttpOnly Cookies, OAuth2, and PKCE",
  "description": "Designs secure browser authentication flows using OAuth2 Authorization Code + PKCE, HttpOnly/SameSite cookies, CSRF defenses, silent token refresh, and protected route guards.",
  "category": "Frontend & Web Engineering",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "App Topology",
      "detail": "SPA + separate API domain, same-origin BFF/Next.js proxy, or multi-subdomain architecture."
    },
    {
      "field": "Identity Provider / Auth Spec",
      "detail": "OAuth2/OIDC provider (Auth0, Cognito, Clerk, Supabase, custom) and token/cookie endpoints."
    },
    {
      "field": "CORS & Cookie Constraints",
      "detail": "Same-site vs. cross-site origin setup, subdomain sharing, and HTTPS requirements."
    },
    {
      "field": "Route Protection Needs",
      "detail": "Public vs. authenticated routes, role-based UI gating, and post-login redirect behavior."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Select BFF or Cookie-Based Session Architecture",
      "actions": [
        "Configure the backend or Next.js/BFF route handlers to set `HttpOnly; Secure; SameSite=Lax; Path=/` session cookies.",
        "If using OAuth2 directly in a public client, implement Authorization Code + PKCE (`code_verifier`, `code_challenge`) and exchange codes on a BFF when possible."
      ]
    },
    {
      "stepTitle": "Harden OAuth2 State and Redirect Validation",
      "actions": [
        "Generate a cryptographically random `state` parameter before redirecting to the IdP and verify it on callback to block Login CSRF.",
        "Validate `returnTo` / `next` redirect URLs against a strict relative-path allowlist (`/^/[^/\\]/`) to prevent Open Redirect attacks."
      ]
    },
    {
      "stepTitle": "Implement Single-Flight Refresh Mutex",
      "actions": [
        "Wrap the HTTP client (fetch/axios interceptor) so a 401 response awaits a single shared `refreshPromise` rather than firing N parallel refresh calls.",
        "On refresh failure, clear client caches/stores, broadcast logout across tabs (`BroadcastChannel`), and redirect to login."
      ]
    },
    {
      "stepTitle": "Protect Routes and Enforce CSRF Defenses",
      "actions": [
        "Guard authenticated routes in server middleware/loaders first, and render neutral loading states (never flash protected UI) while client auth resolves.",
        "Ensure state-changing requests use `SameSite=Lax/Strict` plus CSRF anti-forgery tokens or custom header checks if cross-origin credentials are enabled."
      ]
    },
    {
      "stepTitle": "Audit Token Exposure and Multi-Tab Sync",
      "actions": [
        "Verify zero tokens appear in URL fragments, `localStorage`, browser history, or client-side analytics logs.",
        "Test concurrent 401s, expired refresh tokens, and multi-tab sign-out scenarios."
      ]
    }
  ],
  "rules": [
    "Cookie Flag Rule: production session cookies must carry `HttpOnly`, `Secure`, and `SameSite=Lax` (or `Strict`).",
    "Open Redirect Guard: reject any `redirect` query param containing `://`, `//`, or `\\`; allow only same-origin relative paths.",
    "Single-Flight Refresh Rule: at most 1 `/auth/refresh` request may be in flight per browser tab at any instant."
  ],
  "pitfalls": [
    "Storing JWTs in `localStorage` for convenience, exposing full account takeover to any third-party script or XSS bug.",
    "Allowing 5 parallel dashboard API calls returning 401 to trigger 5 simultaneous refresh-token rotations, invalidating the session on the 2nd call.",
    "Relying solely on client-side `<ProtectedRoute>` without server-side session checks on data endpoints and SSR pages."
  ],
  "checklist": [
    "Cookie/BFF or PKCE authentication flow implementation.",
    "Single-flight 401 refresh interceptor with clean logout fallback.",
    "Open-redirect-safe `returnTo` validator and `state` CSRF check.",
    "Verified zero token persistence in `localStorage` and multi-tab logout sync."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
