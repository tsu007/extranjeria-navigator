# Source verification and freshness policy

## Verification record

Every procedure module must include a record in this format:

```yaml
procedure_id: example-procedure
title: Official procedure title
jurisdiction: Spain
last_verified: YYYY-MM-DD
status: needs_review
legal_basis:
  - https://www.boe.es/...
official_sources:
  - https://...
forms_fees_sources:
  - https://...
transitional_rules_checked: false
known_uncertainties:
  - Confirm current form and filing channel
```

## Rules

- Use the consolidated BOE text, not an old PDF or an unofficial summary.
- Check amendments and transitional provisions.
- Check the current procedure sheet and the competent authority.
- Check the current form version and fee amount independently.
- Record when each source was accessed.
- Distinguish statutory deadlines from internal processing targets and appointment availability.
- If official sources conflict, do not resolve the conflict by guessing. Explain it and escalate to the authority or a lawyer.
- If a source is inaccessible, mark the point as unverified.
- A page's publication date is not the same as the date the legal content was verified.
- Recheck high-change topics before every answer involving a deadline, fee, form or eligibility condition.

## Review cadence (operational suggestion, not legal rule)

- High-risk / deadline-sensitive procedures: verify at point of use.
- Forms and fees: verify at point of use.
- General route descriptions: review at least quarterly.
- Local office directories: review at least quarterly and before giving an address.
- Archived routes: preserve old material only with a clear historical label.

## Evidence labels

- **Verified:** directly supported by current official source checked in the current research.
- **Needs confirmation:** source exists but applicability or currentness is uncertain.
- **Unverified:** no current official confirmation.
- **Secondary explanation:** non-governmental explanation, never sole basis for a legal rule.
