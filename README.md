# Recipient Call Screening

A working residential landline call-screening prototype built around Asterisk, a Grandstream HT813 FXO/FXS gateway, speech-to-text, and a SIP/PSTN connection.

**Deployment context:** These results come from a residential Comcast/Xfinity voice line with its existing call-screening protections enabled. RCS operates downstream of those protections: its logs cover calls that reached the household's RCS gateway after carrier-side screening, not all calls received by the carrier. This provides evidence of additional screening activity alongside existing protection, rather than a controlled comparison or a verified count of scams.

<!-- RCS-STATS:BEGIN -->
<!-- RCS-STATS-TOTAL events=567 calls=162 -->
## Live deployment statistics

**Log coverage:** 2026-10-02 through 2026-12-31 (UTC dates).

**Snapshot:** 2027-01-01 (UTC); refreshed daily from an active household installation.

### Cumulative screening activity

| Recorded event | Count |
| --- | ---: |
| Recipient-name checks rejected | 141 |
| Number or prefix blocked | 0 |
| Recipient-name checks passed | 30 |
| Trusted-number bypasses | 144 |
| Recognition errors logged | 5 |
| Empty recognition results (including retries) | 39 |
| Unknown-number lookups | 208 |
| Other log events | 0 |
| **Total log events** | **567** |

These are log events, not unique calls or callers. A single call can generate multiple events.

### Individually tracked calls

319 older log events (2026-10-02 through 2026-11-18) lack call IDs and are excluded from the per-call breakdown.

**162 distinct call IDs** recorded from 2026-11-19 through 2026-12-31.

| Recorded call-level decision | Calls |
| --- | ---: |
| Recipient-name rejection recorded | 56 |
| Number or prefix block recorded | 0 |
| Successful recipient check recorded | 10 |
| Trusted-number bypass recorded | 78 |
| Recognition error recorded | 0 |
| No definitive decision recorded | 18 |
| Multiple decision types recorded | 0 |
| **Total tracked calls** | **162** |

A rejection is a screening outcome, not proof that a caller was a scammer. A pass or trusted-number bypass is not proof of caller identity or successful connection. Recognition errors may take the configured fail-open path; calls without a recorded definitive decision are not counted as explicit rejections. The figures do not establish a fraud-prevention rate or guarantee protection.

Only aggregate counts and date-level coverage are published; no names, telephone numbers, transcripts, recordings, call IDs, or individual call timestamps are included.
<!-- RCS-STATS:END -->

## Product rule

The screening question is deliberately simple:

> Hello. Who are you calling for?

On the first call from a telephone number, the caller must provide the correct name of an intended household recipient. A correct answer admits that number and, when automatic whitelisting is enabled, adds it to the household's trusted-number whitelist. An incorrect answer is rejected.

On subsequent calls, a whitelisted number is allowed through without repeating the question. Household members can revoke or edit that trust decision; removing a number from the whitelist makes it undergo screening again. A separately blocked number takes precedence over whitelist status.

**Automatic whitelisting.** The household installation remembers a number after a successful check. The operator can review, remove or clear trusted entries. Screening every eligible call instead requires bypassing the trusted-number shortcut, including for previously saved numbers.

**Screening failures.** The choice of how to handle internal screening or speech-recognition errors is independent of the trusted-number policy. The two routing options are:
- **Allow the call through (fail open):** prioritize not missing potentially important calls.
- **Reject the call (fail closed):** prioritize not allowing unscreened calls through.

The original household uses **allow the call through** to reduce the risk of missing an important call. Each implementation determines who controls these policies and whether subscribers can see or change them directly.

A caller's claimed identity, profession, relationship, urgency, explanation, or persuasive ability is not evidence and must never override the recipient check. The whitelist is a convenience feature based on the calling number, not proof of the caller's identity; caller-ID spoofing remains a residual risk.

This is **recipient-based call screening with optional repeat-caller whitelisting and configurable failure handling**. It is intended as a convenience feature, not as foolproof fraud prevention, caller authentication, or a security guarantee.

## Prototype status and implementation notes

This repository is a source snapshot of the working prototype. Its SQLite database has separate trusted-number, blocked-number, and blocked-prefix lists. A successful first-time recipient-name match currently adds the calling number to the trusted list, so repeat calls bypass the prompt. The live household configuration and call database are intentionally excluded.

The current speech-to-text matcher accepts configured recipient names and includes fuzzy single-token matching to tolerate transcription variation. This is transcription matching, not an assessment of the caller's explanation.

In this source snapshot, `agi-bin/screening.py` handles trusted-list lookups and additions. `extensions.conf` routes trusted numbers and specified AGI or recognition failures to the ring path. These choices are expressed in the screening logic and dialplan. This snapshot includes no subscriber settings page. The error path cannot guarantee service during hardware, network or telephone outages.

## Architecture

`Comcast/Xfinity voice line -> HT813 FXO -> Asterisk -> screening prompt + speech transcription -> recipient-name check -> HT813 FXS -> household phones`

The prototype uses local Asterisk dialplan/AGI integration and a configurable transcription endpoint. See `docker-compose.yml`, `extensions.conf`, and `agi-bin/screening.py` for the current implementation.

## Configuration

Create a household-specific `allowed_names.json` from `allowed_names.example.json`. Keep it local; it contains private household information and is excluded from version control.

Do not commit live SIP credentials, phone numbers, call recordings, transcripts, or the SQLite call database.

## Licensing / evaluation

This is a technical reference and development record. Publication does not grant a software license. See [usage and licensing](docs/LICENSING.md) and [the public deployment report](https://preventthering.org).


### Standalone naming

The container is `rcs-asterisk`. Set `RCS_WHISPER_URL` to a compatible speech-to-text HTTP endpoint (default `http://127.0.0.1:18080/inference`). The household names file is mounted at `/etc/rcs/allowed_names.json`; persistent data is mounted at `/var/lib/asterisk/rcs`. Provide Asterisk-compatible prompt recordings under `sounds/`: `rcs-screen-prompt.wav`, `rcs-screen-retry.wav`, and `rcs-wrong-number.wav`. Supply your own local, untracked pjsip.conf and adapt the gateway address in extensions.conf for each installation. The address 192.0.2.10 is a documentation-only placeholder and must be replaced before use. This snapshot is not a validated turnkey installation; do not apply it to an existing live telephone service without migration and acceptance testing.
