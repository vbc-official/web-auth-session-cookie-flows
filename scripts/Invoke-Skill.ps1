<#
.SYNOPSIS
PowerShell runner for standalone skill repository web-auth-session-cookie-flows.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/web-auth-session-cookie-flows'
)

$ErrorActionPreference = 'Stop'
$SkillId = '013'
$SkillSlug = 'web-auth-session-cookie-flows'
$RepoUrl = 'https://github.com/vbc-official/web-auth-session-cookie-flows.git'

$RequiredInputs = @(
    @{ Field = 'App Topology'; Detail = 'SPA + separate API domain, same-origin BFF/Next.js proxy, or multi-subdomain architecture.' },
    @{ Field = 'Identity Provider / Auth Spec'; Detail = 'OAuth2/OIDC provider (Auth0, Cognito, Clerk, Supabase, custom) and token/cookie endpoints.' },
    @{ Field = 'CORS & Cookie Constraints'; Detail = 'Same-site vs. cross-site origin setup, subdomain sharing, and HTTPS requirements.' },
    @{ Field = 'Route Protection Needs'; Detail = 'Public vs. authenticated routes, role-based UI gating, and post-login redirect behavior.' }
)
$Checklist = @(
    'Cookie/BFF or PKCE authentication flow implementation.',
    'Single-flight 401 refresh interceptor with clean logout fallback.',
    'Open-redirect-safe `returnTo` validator and `state` CSRF check.',
    'Verified zero token persistence in `localStorage` and multi-tab logout sync.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Secure Frontend Auth Flows with HttpOnly Cookies, OAuth2, and PKCE'
            Category = 'Frontend & Web Engineering'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
