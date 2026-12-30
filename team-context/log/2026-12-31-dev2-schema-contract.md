# Shared format: board, organization, role families, reason codes

- Who: Dev 2
- Branch / PR: `feat/models-schema-contract`

## Done

- `RawListing` gets `board` and `organization`, both defaulting to `None` (C1 in the Dev 1 plan)
- `RoleFamily`: 12 values; `Opportunity.role_family` now accepts only these
- `CheckResult` (pass, fail, unknown) and `ReasonCode` for validation, review and expiry decisions
- Tests for the defaults and for an unknown role family being refused

## Not done, or decided against

- Collectors and the admin import do not fill `board` or `organization` yet; their owners do that
- No database change; the catalogue tables come in their own PR

## Mistakes and fixes

none

## Next

- Dev 1: set `board` and `organization` in the collectors (the company list has both)
- Dev 3: `profiles.roles` should use `RoleFamily` values
