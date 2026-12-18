import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
