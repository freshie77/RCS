# RCS standalone release preparation


## Established decisions

- Protect older adults and families from unwanted and potentially fraudulent telephone calls.
- RCS is a standalone telephone-screening project. Television captioning, HDMI capture, unrelated services and additional computers are outside its scope.
- Do not include real household names, phone numbers, credentials, recordings, transcripts, call databases, voice models, deployment-specific addresses or private infrastructure.
- Preserve existing working deployments. This development repository does not authorize migration, installation or changes to any live phone service.

## Candidate status

The source implements Asterisk AGI recipient matching, trusted-number and blocked-number lookups, retry on empty recognition, and the existing recognition-error fail-open behavior. It uses an independently configured local HTTP speech-to-text service. The screening logic and dialplan implement the household’s choices for automatic trust and error routing. Subscriber access to these choices depends on the implementation. Unique call identifiers and other later production enhancements require reconciliation and testing as part of release engineering.

The gateway address is a documentation-only placeholder. The local SIP configuration and prompt recordings must be supplied by the installer. This repository is not a validated turnkey installation. North American phone-number normalization and English ASCII matching require further international and accessibility validation.

## Release gates

1. Confirm rights and usage terms before distributing a licensed release. See [usage and licensing](LICENSING.md).

2. Confirm source provenance, third-party dependencies and license obligations, including the Asterisk interface and any container image, model or audio distributed. Do not relicense upstream components.
3. Verify the complete release tree and commit history contain no secrets, personal data, unrelated software or private deployment details.
4. Complete independent speech-recognition setup and safe SIP/prompt configuration documentation. Add reproducible synthetic regression tests and validate an isolated end-to-end telephony lab: pass, reject, empty recognition, unavailable service, trust/block precedence, outbound dialing, and emergency routing without placing a real emergency call. Test safe bypass/rollback before any essential household installation.
5. Review audio and transcript handling, accessibility, fail-open limitations, and caller-ID spoofing risks. RCS is not caller authentication or a guarantee of scam prevention.

## Licensing references

- Open Source Initiative definition: https://opensource.org/osd
- U.S. Copyright Office, computer programs: https://www.copyright.gov/register/tx-programs.html
- GNU GPL FAQ: https://www.gnu.org/licenses/gpl-faq.html

## Deployment statistics

The owner authorized a daily aggregate-only README update from the existing household log. The reporting code is independently configurable and opens the database read-only. It must remain free of household data and private deployment details; only cumulative event counts, deduplicated tracked-call counts and date-level coverage may leave the host. See [Deployment statistics](DEPLOYMENT-STATISTICS.md). The reporting service is separate from call screening and must never alter the live telephone system.

## Next action

Finish standalone installation preparation, provenance review, and end-to-end lab testing.
