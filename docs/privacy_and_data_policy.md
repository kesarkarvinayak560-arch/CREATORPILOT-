# Privacy and data policy

Applies to creators using CreatorPilot. Written for India's DPDP Act 2023 and GDPR.

## What we store

- Account: name, email, password hash (bcrypt) or Google identity.
- Preferences: niche, language, goal, notification settings.
- Uploaded media and derived data (transcripts, frames, analyses, clips).
- Connected platform accounts: OAuth tokens encrypted at rest (Fernet).
- Public data about channels the creator asks us to compare against.

## What we do not do

- Sell data or use one creator's private data to make suggestions for another.
- Download videos from YouTube. Repurposing works on files the creator uploads.
- Publish anything without the creator reviewing it first.

## Creator rights (implemented)

| Right | How |
|---|---|
| Access / portability | `GET /api/v1/privacy/export` returns everything stored, as JSON (secrets excluded) |
| Erasure | `POST /api/v1/privacy/erase?confirm=DELETE` deletes the account, all rows (database cascade) and all stored files |
| Withdraw platform consent | `DELETE /api/v1/publish/accounts/{id}` deletes stored tokens |

Each export and erase is recorded in `deletion_requests` and `audit_logs`.

## Retention

- External API data: refreshed or deleted within 30 days (`data_source_records.expires_at`).
- Uploaded source videos: kept until the creator deletes them or the account.
- Logs: request metadata only (no request bodies), 30 days.

## Third parties

Anthropic (LLM generation, when enabled), Google/YouTube and Meta (only when
the creator connects them). Only the minimum context needed is sent.
