# Secure Frontend Auth Flows with HttpOnly Cookies, OAuth2, and PKCE (Luồng Xác thực Frontend Bảo mật với HttpOnly Cookies, OAuth2 và PKCE)

> **Category / Danh mục:** Frontend & Web Engineering | **Repository:** `vbc-official/web-auth-session-cookie-flows` | **License:** MIT

- **EN:** Designs secure browser authentication flows using OAuth2 Authorization Code + PKCE, HttpOnly/SameSite cookies, CSRF defenses, silent token refresh, and protected route guards.
- **VI:** **Luồng Xác thực Frontend Bảo mật với HttpOnly Cookies, OAuth2 và PKCE** - Thiết kế luồng xác thực trình duyệt an toàn bằng OAuth2 Authorization Code + PKCE, cookie HttpOnly/SameSite, chống CSRF, làm mới token âm thầm và bảo vệ route.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Secure Frontend Auth Flows with HttpOnly Cookies, OAuth2, and PKCE** (**Luồng Xác thực Frontend Bảo mật với HttpOnly Cookies, OAuth2 và PKCE**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Implementing login, SSO/OAuth2, or session refresh in a SPA or SSR web application.
- Migrating away from storing JWT access/refresh tokens in `localStorage` or `sessionStorage`.
- Fixing race conditions where parallel 401 responses trigger multiple concurrent refresh-token requests and log the user out.
- Hardening auth redirects against Open Redirect, CSRF, and token-leakage vulnerabilities.

**Sample Prompts (EN / VI):**
- *"Use `web-auth-session-cookie-flows` to execute Secure Frontend Auth Flows with HttpOnly Cookies, OAuth2, and PKCE for my current project."*
- *"Áp dụng skill `web-auth-session-cookie-flows` (Luồng Xác thực Frontend Bảo mật với HttpOnly Cookies, OAuth2 và PKCE) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Secure Frontend Auth Flows with HttpOnly Cookies, OAuth2, and PKCE."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Never store long-lived refresh tokens or sensitive session JWTs in `localStorage` or `sessionStorage` where XSS can exfiltrate them.
- Use `HttpOnly`, `Secure`, `SameSite=Lax` (or `Strict`) cookies managed by the backend/BFF for session persistence.
- Always use OAuth2 Authorization Code Flow with PKCE (`S256`) and cryptographic `state`/`nonce` validation; never use the deprecated Implicit Flow.
- Deduplicate concurrent 401 refresh calls behind a single shared in-flight Promise mutex.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **App Topology** | SPA + separate API domain, same-origin BFF/Next.js proxy, or multi-subdomain architecture. |
| **Identity Provider / Auth Spec** | OAuth2/OIDC provider (Auth0, Cognito, Clerk, Supabase, custom) and token/cookie endpoints. |
| **CORS & Cookie Constraints** | Same-site vs. cross-site origin setup, subdomain sharing, and HTTPS requirements. |
| **Route Protection Needs** | Public vs. authenticated routes, role-based UI gating, and post-login redirect behavior. |

**Sample JSON Payload (`input.json`):**
```json
{
  "App Topology": "<SPA + separate API domain, same-origin BFF/Next.>",
  "Identity Provider / Auth Spec": "<OAuth2/OIDC provider (Auth0, Cognito, Clerk, Sup>",
  "CORS & Cookie Constraints": "<Same-site vs. cross-site origin setup, subdomain>",
  "Route Protection Needs": "<Public vs. authenticated routes, role-based UI g>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Select BFF or Cookie-Based Session Architecture
  - Configure the backend or Next.js/BFF route handlers to set `HttpOnly; Secure; SameSite=Lax; Path=/` session cookies.
  - If using OAuth2 directly in a public client, implement Authorization Code + PKCE (`code_verifier`, `code_challenge`) and exchange codes on a BFF when possible.

### Step 2: Harden OAuth2 State and Redirect Validation
  - Generate a cryptographically random `state` parameter before redirecting to the IdP and verify it on callback to block Login CSRF.
  - Validate `returnTo` / `next` redirect URLs against a strict relative-path allowlist (`/^/[^/\]/`) to prevent Open Redirect attacks.

### Step 3: Implement Single-Flight Refresh Mutex
  - Wrap the HTTP client (fetch/axios interceptor) so a 401 response awaits a single shared `refreshPromise` rather than firing N parallel refresh calls.
  - On refresh failure, clear client caches/stores, broadcast logout across tabs (`BroadcastChannel`), and redirect to login.

### Step 4: Protect Routes and Enforce CSRF Defenses
  - Guard authenticated routes in server middleware/loaders first, and render neutral loading states (never flash protected UI) while client auth resolves.
  - Ensure state-changing requests use `SameSite=Lax/Strict` plus CSRF anti-forgery tokens or custom header checks if cross-origin credentials are enabled.

### Step 5: Audit Token Exposure and Multi-Tab Sync
  - Verify zero tokens appear in URL fragments, `localStorage`, browser history, or client-side analytics logs.
  - Test concurrent 401s, expired refresh tokens, and multi-tab sign-out scenarios.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Cookie Flag Rule: production session cookies must carry `HttpOnly`, `Secure`, and `SameSite=Lax` (or `Strict`).
- Open Redirect Guard: reject any `redirect` query param containing `://`, `//`, or `\`; allow only same-origin relative paths.
- Single-Flight Refresh Rule: at most 1 `/auth/refresh` request may be in flight per browser tab at any instant.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Storing JWTs in `localStorage` for convenience, exposing full account takeover to any third-party script or XSS bug.
- [!] Allowing 5 parallel dashboard API calls returning 401 to trigger 5 simultaneous refresh-token rotations, invalidating the session on the 2nd call.
- [!] Relying solely on client-side `<ProtectedRoute>` without server-side session checks on data endpoints and SSR pages.

### Verification Checklist
- [ ] Cookie/BFF or PKCE authentication flow implementation.
- [ ] Single-flight 401 refresh interceptor with clean logout fallback.
- [ ] Open-redirect-safe `returnTo` validator and `state` CSRF check.
- [ ] Verified zero token persistence in `localStorage` and multi-tab logout sync.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/web-auth-session-cookie-flows.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\web-auth-session-cookie-flows` (Windows) or `~/.gemini/config/plugins/web-auth-session-cookie-flows` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/web-auth-session-cookie-flows/` into `.agents/skills/web-auth-session-cookie-flows` or `.claude/skills/web-auth-session-cookie-flows`.

### Repository Layout / Cấu trúc tệp
```text
web-auth-session-cookie-flows/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/web-auth-session-cookie-flows/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
