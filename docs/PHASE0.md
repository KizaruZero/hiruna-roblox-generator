# Phase 0 acceptance criteria

Use one account owned by the tester and the official website/client. Complete any requested verification manually. Stop if blocked. Never include passwords, cookies, codes, screenshots with personal data or account identifiers in reports or this repository.

| Checkpoint | Pass criterion | Actual live result |
|---|---|---|
| Registration | The official site confirms creation and the user can see their own account. | Not tested |
| Re-login | After logging out, the user can manually sign back into the same account. | Not tested |
| Play | The user can enter an eligible experience with the official client and play normally. | Not tested |

The GUI records the tester's confirmation and timestamp only. Its PASS state is not an independently verified remote result. A blocked step prevents passing subsequent checkpoints.

## Further phases
- Finish the live acceptance test in the tester's Windows environment.
- Record genuine requirements and blockers without sensitive data.
- Explore official Open Cloud/OAuth capabilities only for authorized integrations of existing accounts or creator experiences. Do not use internal endpoints, credential sharing, simulated browser interaction, or scale registration.
- No automated bulk account-generation phase is authorized.
