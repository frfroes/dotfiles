---
user-invocable: true
name: anti-bot-research
description: "Research anti-scraping defenses of a competitor system and evaluate proxy solutions to bypass them. Use this skill when extraction is being blocked by a competitor's anti-bot measures, when you need to investigate WAF/CDN defenses, or when evaluating proxy services (ZenRows, Webshare) for bypassing rate limits and bot detection. Trigger on phrases like 'blocked by <system>', 'anti-bot', 'scraping defenses', 'proxy evaluation', 'WAF bypass', 'rate limited by <competitor>'."
---

# Anti-Bot Research

Investigate how a competitor system blocks our extraction attempts and evaluate proxy solutions to bypass those defenses. Produces a research directory with defense analysis, proxy capability reports, and a concrete solution proposal.

## Arguments

Takes the target system name as the first argument (e.g., `/anti-bot-research timely`).

If no argument is provided, ask the user which system to investigate.

## Output

```
./research/
├── <system>-defenses.md       # What's blocking us and how
├── zenrows-capabilities.md    # ZenRows feature analysis
├── webshare-capabilities.md   # Webshare feature analysis
└── solution-proposal.md       # Unified recommendation
```

## Workflow

### Step 1: Gather Existing Codebase Context

Before launching any subagents, read the adapter code to understand what's already built. This avoids wasting a subagent on codebase audit.

Read these files for the target system (replace `<system>` with the adapter name):

```
src/apps/migrator/lib/migrator/adapters/<system>.ex
src/apps/migrator/lib/migrator/adapters/<system>/helpers/api.ex
src/apps/migrator/lib/migrator/adapters/<system>/helpers/response_handler.ex
src/apps/migrator/lib/migrator/adapters/helpers/api.ex
src/apps/migrator/lib/migrator/adapters/helpers/retry_config.ex
```

Summarize what you find into a context block covering:
- Auth mechanism (cookie-based, OAuth, token, etc.)
- Current proxy setup (default proxy, rotation logic)
- Rate limit handling (which status codes, backoff strategy)
- Known blocking patterns (redirects, error pages, PIN locks, etc.)
- Sleep/delay configuration (per-system timings)

This context block gets passed to all subagents so they don't rediscover known information.

### Step 2: Ask User to Log In

Tell the user:

> "I need to inspect live traffic from [System Name] to understand their anti-bot defenses.
> Please:
> 1. Open Chrome and go to [login URL from adapter code]
> 2. Log in with credentials for a test location
> 3. Navigate to the dashboard
> 4. Tell me when you're ready"

Find the login URL from the adapter code:
```
Grep: pattern="@url|base_url|login_url" path=src/apps/migrator/lib/migrator/adapters/<system>/
```

**Wait for user confirmation before proceeding.**

### Step 3: Create Research Directory

```bash
mkdir -p ./research
```

### Step 4: Launch All 3 Subagents

Once the user confirms they're logged in, launch all 3 subagents simultaneously.

#### Subagent 1 — Live Defense Forensics (foreground)

**Agent type:** `competitor-api-discovery`

This subagent uses Chrome DevTools to inspect live traffic. Its goal is defense analysis, NOT entity discovery. Pass the codebase context from Step 1.

**Prompt template:**

```
You are investigating anti-bot defenses for {system_name}, NOT discovering API endpoints for entity extraction.

## Existing Codebase Context (do NOT re-research)
{codebase_context_block}

## Your Mission
Analyze how {system_name} detects and blocks automated requests. Write findings to ./research/{system_name}-defenses.md

## Investigation Steps

### 1. Inspect Response Headers
Navigate to several pages and capture full response headers for each request.

Use list_network_requests and get_network_request to capture:
- Server header (nginx, cloudflare, etc.)
- WAF indicators: cf-ray, x-cache, x-amz-cf-id, x-sucuri-id, x-powered-by
- Security headers: x-frame-options, content-security-policy, strict-transport-security
- Rate limit headers: x-ratelimit-*, retry-after, x-rate-limit-*
- Custom headers: anything non-standard that could indicate bot detection
- Set-Cookie patterns: session cookies, tracking cookies, __cf_bm, __RequestVerificationToken, etc.

### 2. Inspect Auth Token Lifecycle
Use evaluate_script to check:
- What's in localStorage and sessionStorage (tokens, sessions, fingerprints)
- Cookie values and their expiry patterns
- Whether tokens rotate on each request or are long-lived
- Any JS-set tracking cookies (bot detection fingerprints)

```javascript
// Check all storage
() => ({
  localStorage: Object.fromEntries(Object.entries(localStorage)),
  sessionStorage: Object.fromEntries(Object.entries(sessionStorage)),
  cookies: document.cookie
})
```

### 3. Identify Bot Detection Mechanisms
Look for evidence of:
- **JS challenges**: Scripts from known providers (Cloudflare Turnstile, DataDome, PerimeterX, Shape Security, Akamai Bot Manager)
- **Browser fingerprinting**: canvas, WebGL, AudioContext, navigator.plugins checks
- **TLS fingerprinting**: JA3/JA4 — note if requests from different clients get different responses
- **Behavioral detection**: mouse movement tracking, scroll event listeners, timing checks

Check for fingerprinting scripts:
```javascript
() => {
  const scripts = Array.from(document.querySelectorAll('script[src]')).map(s => s.src);
  const suspicious = scripts.filter(s =>
    /cloudflare|datadome|perimeterx|shape|akamai|kasada|imperva|incapsula|distil/i.test(s)
  );
  return { all_scripts: scripts.length, suspicious_scripts: suspicious };
}
```

### 4. Test Rate Limit Behavior
Navigate rapidly between several pages (click through 5-6 pages in quick succession). Observe:
- Do responses change after rapid navigation?
- Are you redirected to a challenge page?
- Do new cookies appear?
- Does the response time increase significantly?

### 5. Check for Public API / OAuth
Look for:
- API documentation links in the app
- OAuth consent screens
- Developer portal references
- API keys in localStorage/network requests

### 6. Write Defense Report
Write to ./research/{system_name}-defenses.md with this structure:

# {System Name} Anti-Bot Defense Analysis

## WAF / CDN
- Provider identified: [name or "none detected"]
- Evidence: [headers, scripts, behavior]

## Authentication Pattern
- Type: [cookie, token, OAuth, etc.]
- Token lifecycle: [rotation frequency, expiry]
- Required headers for authenticated requests: [list]

## Bot Detection
- JS-based detection: [yes/no, provider if identified]
- TLS fingerprinting: [suspected/confirmed/none]
- Browser fingerprinting: [techniques observed]
- Behavioral analysis: [evidence of mouse/scroll/timing tracking]

## Rate Limiting
- Rate limit mechanism: [per-IP, per-session, per-account, per-endpoint]
- Limit thresholds observed: [if detectable]
- How blocks manifest: [HTTP status codes, redirects, empty responses, challenge pages]
- Rate limit headers: [x-ratelimit-* values]

## Blocking Patterns
- [List each blocking pattern observed with HTTP status code / behavior]
- [Note which are already handled in the codebase vs new]

## Sample Request Signatures
### Successful Request
[Full headers from a successful authenticated request]

### Blocked Request (if observed)
[Headers/status from a blocked request]

## Public API Assessment
- Has public API: [yes/no]
- OAuth available: [yes/no]
- API docs URL: [if found]
- Viability for extraction: [assessment]
```

#### Subagent 2 — ZenRows Deep-Dive (background)

**Agent type:** `web-search-agent`

**Prompt template:**

```
Research ZenRows proxy service capabilities for bypassing anti-bot defenses on web scraping targets. Write a comprehensive capability report to ./research/zenrows-capabilities.md

## Research Strategy
1. First, try WebFetch on these documentation entry points:
   - https://www.zenrows.com/knowledgehub
   - https://docs.zenrows.com/first-steps/welcome
2. Follow links to pages covering the topics below
3. If WebFetch returns empty/useless content for any page, fall back to WebSearch:
   - "ZenRows [topic] documentation"
   - "ZenRows [topic] features"
   - Also search for blog posts and community discussions

## Topics to Cover
Research and document each of these:

1. **Anti-Bot Bypass Features**
   - JS rendering / headless browser mode
   - Stealth mode / browser impersonation
   - Automatic CAPTCHA solving
   - Challenge page bypass (Cloudflare, Akamai, Imperva, DataDome)

2. **Proxy Infrastructure**
   - Residential vs datacenter proxies — availability, quality
   - IP rotation options and frequency control
   - Sticky sessions (how long, configurable?)
   - Pool size and diversity

3. **TLS / Fingerprint Handling**
   - TLS fingerprint spoofing (JA3/JA4)
   - Browser fingerprint emulation
   - User-Agent management

4. **Request Configuration**
   - Custom headers support
   - Custom cookies support
   - Session persistence across requests
   - Referer and Origin header handling

5. **API Interface**
   - HTTP proxy mode vs direct API vs SDK
   - How to integrate (request format, authentication)
   - Concurrency limits per plan
   - Response format (do they add/modify headers?)

6. **Geolocation**
   - Country/city targeting available?
   - Which countries/regions?

7. **Pricing**
   - Pricing tiers relevant to production usage (thousands of requests/day)
   - Cost per request by feature (JS render vs basic, residential vs datacenter)
   - Bandwidth limits

8. **Known Limitations**
   - Documented failure cases
   - Sites/WAFs known to be problematic
   - Latency overhead
   - Any relevant community complaints

## Output Format
Write to ./research/zenrows-capabilities.md with a section for each topic above. Include specific configuration examples (curl commands, API params) where available.
```

#### Subagent 3 — Webshare Deep-Dive (background)

**Agent type:** `web-search-agent`

**Prompt template:**

```
Research Webshare proxy service capabilities for bypassing anti-bot defenses on web scraping targets. Write a comprehensive capability report to ./research/webshare-capabilities.md

## Research Strategy
1. First, try WebFetch on these documentation entry points:
   - https://help.webshare.io/en/collections/10514697-products-features
   - https://apidocs.webshare.io/
2. Follow links to pages covering the topics below
3. If WebFetch returns empty/useless content for any page, fall back to WebSearch:
   - "Webshare proxy [topic]"
   - "Webshare [topic] features"
   - Also search for reviews and community discussions

## Topics to Cover
Research and document each of these:

1. **Proxy Types**
   - Residential proxies (quality, pool size, countries)
   - Datacenter proxies (dedicated vs shared, performance)
   - ISP / static residential proxies
   - Mobile proxies (if available)

2. **Rotation Mechanisms**
   - Automatic rotation (how it works)
   - Sticky IPs (duration, configurable?)
   - Manual rotation via API
   - Per-request vs time-based rotation

3. **Authentication**
   - Username/password auth
   - IP whitelisting
   - API key management
   - Sub-user support

4. **Protocol Support**
   - HTTP / HTTPS
   - SOCKS5
   - Connection methods (direct proxy, backconnect)

5. **Fingerprint / Detection**
   - Does Webshare modify or neutralize headers?
   - TLS fingerprint characteristics (datacenter vs residential)
   - Does it just route traffic or does it add anti-detection?
   - Known detection patterns (ASN, IP reputation databases)

6. **Performance**
   - Concurrent connection limits
   - Throughput / bandwidth
   - Latency characteristics
   - Uptime / reliability

7. **API Capabilities**
   - Proxy list retrieval
   - Usage stats
   - Configuration management
   - Programmatic proxy rotation

8. **Geolocation**
   - Country/city targeting
   - Available regions

9. **Pricing**
   - Pricing model (bandwidth vs per-request vs monthly)
   - Tiers relevant to production usage
   - Cost comparison (residential vs datacenter)

10. **Known Limitations**
    - Documented failure cases
    - Sites known to block Webshare IPs
    - ASN reputation issues
    - Community feedback on reliability

## Output Format
Write to ./research/webshare-capabilities.md with a section for each topic above. Include specific configuration examples (API calls, proxy URLs) where available.
```

### Step 5: Synthesize Solution Proposal

After all 3 subagents complete, read all research files:

```
./research/<system>-defenses.md
./research/zenrows-capabilities.md
./research/webshare-capabilities.md
```

Also re-read the codebase context from Step 1.

Write `./research/solution-proposal.md` with the following structure:

```markdown
# Solution Proposal: Bypassing {System Name} Anti-Bot Defenses

## 1. Defense Summary
Brief summary of what's blocking us and why naive approaches fail.
Map each defense to its impact on our extraction.

## 2. Solution Options (ranked by confidence)

### Option A: [Name]
- **Approach:** [e.g., "ZenRows with residential proxies + JS rendering"]
- **Why it should work:** Map specific proxy features → specific defenses
- **Implementation sketch:** Key configuration (headers, proxy setup, Elixir code changes)
- **Risks / failure modes:** What could still go wrong
- **Estimated cost:** At our extraction volume (estimate requests/day)

### Option B: [Name]
[Same structure]

### Option C: [Name]
[Same structure]

## 3. Recommended Approach
Pick the single best option. Include:
- Exact proxy service and tier
- Request configuration (headers, rotation strategy, session handling, JS rendering on/off)
- Retry/backoff logic adjustments
- Complementary measures (human-like delays, realistic user-agent rotation, request spacing)

## 4. Integration Points
Map the recommended approach to specific code changes:

| What needs to change | File | Description |
|---------------------|------|-------------|
| Default proxy | `adapters/<system>/helpers/api.ex` | Change @default_proxy |
| New headers | `adapters/<system>/helpers/api.ex` | Update build_headers/3 |
| Retry config | `adapters/helpers/retry_config.ex` | Add/adjust error types |
| Sleep timing | `adapters/helpers/api.ex` | Adjust sleep_range for system |
| [etc.] | | |

## 5. Fallback Plan
If the primary approach fails after testing, what do we try next?
Include a decision tree: "If [symptom], then [action]"

## 6. Open Questions
Things that need a live test to resolve. Frame as testable hypotheses:
- "Hypothesis: Timely blocks based on ASN. Test: Try residential vs datacenter proxy for same request."
- [etc.]
```

### Step 6: Print Summary

After writing all files, print a short summary to the console:

```
## Research Complete

**Target:** {system_name}
**Key finding:** [1-sentence summary of main defense mechanism]
**Recommendation:** [1-sentence summary of recommended approach]

Files written:
- ./research/{system}-defenses.md
- ./research/zenrows-capabilities.md
- ./research/webshare-capabilities.md
- ./research/solution-proposal.md
```
