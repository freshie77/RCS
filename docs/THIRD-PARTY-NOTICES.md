# Third-party components — inventory, pending provenance review

This is an inventory, not a finished attribution file or legal opinion.

| Component | Boundary | Review needed |
| --- | --- | --- |
| Asterisk (Ubuntu package) | Separate telephony application invoked through its dialplan and AGI subprocess interface | Review the installed/distributed version's GPL and other notices. Do not apply RCS's personal-use terms to Asterisk itself. |
| Ubuntu base image and apt packages | Independently acquired upstream dependencies | Preserve applicable package and distribution rights; review any redistribution of built images. |
| Python 3 and standard library (including sqlite3 wrapper) | Runtime / standard library | Preserve upstream licensing; no Python source is vendored. |
| SQLite | Database engine via Python | Independent dependency; confirm package notices. |
| Local speech recognition HTTP service | Separately supplied process or service; no ASR model or private service shipped | User/partner must choose a compatible service and comply with engine/model terms. |
| Grandstream HT813 and SIP/PSTN service | External hardware and telephony service | No firmware or vendor-owned materials are distributed. |
| Prompt audio | User-created locally from sample prompt text | Do not include deployed recordings or voice models without provenance/rights review. |
| Existing Asterisk module configuration | Historical private snapshot includes apparent stock configuration comments | Replace with minimal original configuration in the candidate; confirm no upstream material is improperly relicensed. |

The proposed personal-use license is intended only for original RCS material for which the owner holds the necessary rights. Third-party materials retain their own terms. An external contributor's work and AI-assisted work require separate provenance review; repository control alone does not establish copyright ownership. Review the exact versioned packages and licenses before any public release or container distribution.
