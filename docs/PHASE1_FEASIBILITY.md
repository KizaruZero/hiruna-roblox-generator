# Phase 1 — Registration automation feasibility

**Decision: BLOCKED for unattended live account creation.** Research-only branch; no production account-creation implementation.

## Scope and evidence
The goal was to evaluate whether Hiruna could provision Roblox accounts without manual per-account registration. The user reported that Phase 0/0.1 worked on their Windows PC. That establishes the manual workflow, not unattended automation. No fresh live registration, login, cookie collection, challenge test or bulk operation was performed during this research.

| Path | Evidence | Decision |
| --- | --- | --- |
| Open Cloud | Public API reference supports existing Roblox resources; the Users reference covers retrieval and related operations, not account provisioning. | No supported provisioning endpoint found |
| OAuth 2.0 | Authorization lets an existing Roblox user consent to an app's access; application registration is not user account registration. | Not a signup API |
| Existing-account API key | Grants limited permission to resources owned by a user. | Not a signup API |
| Unofficial browser/HTTP automation | Outside the supported developer provisioning model; no reliability, authorization or compatibility claim established. | Not implemented |
| CAPTCHA/security challenges | Roblox's Creator Third Party App Policy prohibits automated challenge solving and account creation at scale. | Automated solving not implemented |

## Feasibility gate
A live PoC requires a documented, authorized provisioning facility or written permission covering the particular automated registration and security-check workflow. In its absence, do not make calls to unapproved signup endpoints or design retry, challenge bypass, credential harvesting, or account inventory automation.

No claim is made that automation is technically impossible. The evidence does not establish a permitted and reliable path, and a mocked account would not meet the goal of creating a usable live account.

## Alternative for legitimate development tests
Roblox Studio has a multi-client simulation mode for testing your own experience with up to eight simulated clients. This does not create Roblox accounts and is not a replacement for real account provisioning. OAuth can be researched separately for consented actions involving existing accounts.

## Primary references
- [Open Cloud API reference](https://create.roblox.com/docs/cloud)
- [Users API reference](https://create.roblox.com/docs/cloud/reference/features/users)
- [OAuth overview](https://create.roblox.com/docs/cloud/auth/oauth2-overview)
- [OAuth app registration](https://create.roblox.com/docs/cloud/auth/oauth2-registration)
- [API keys](https://create.roblox.com/docs/cloud/auth/api-keys)
- [Creator Third Party App Policy](https://en.help.roblox.com/hc/en-gb/articles/37924211313044-Creator-Third-Party-App-Policy)
- [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes)

The main branch and the functioning Phase 0.1 application are unaffected.
