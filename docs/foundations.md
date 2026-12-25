# Medical terminology, source decoding and cellular evidence

Consider the fictional phrase **screening for diabetes**. The phrase names a condition and gives a reason for an encounter. The record contains no result.

| Step | What to keep |
| --- | --- |
| UMD | Identify candidate terminology records for the target condition, keeping each publisher identifier and version. |
| UMCD | A decoder should distinguish the purpose of the encounter from an assertion that the condition exists. Where meaning is unresolved, show it. |
| OMEP | Preserve context, attach the screening relationship to its target and retain the supporting words as evidence. A receiving application should leave the diagnosis open. |

This is a worked example. The free release accepts structured input. It includes the protocol, SDKs, dictionary and controlled examples. It does not contain the proprietary UMCD source adapters, commercial mappings or a general clinical text parser.

## Universal Medical Dictionary

The English reference edition covers 574,120 publisher identifiers across 12 sources. Identifiers can overlap across sources. Use [the local lookup](quickstart.md) to explore publisher names and identifiers. See [sources and terms](../english-medical-library/ATTRIBUTION.md).

## Universal Medical Concept Decoder

A high match rate alone cannot show whether a decoder preserved the exact site, uncertainty or owner of a detail. Test those distinctions independently. [Explore a fictional example](preview.md) or [request a commercial integration review](https://brockstarmedia.com/contact). No independent overall accuracy claim is made.

## Cell Deployed

Two reports can agree on the number of patients who responded to treatment and disagree about which patients responded. This is an example of the questions we study at Cell Deployed. The investigators decide what each finding means.

The [research library](https://celldeployed.com/) covers questions in cellular medicine and the limits of retrospective evidence. See [the research overview](cell-deployed.md) to ask about an integration. The free protocol and SDKs do not send records to this service.
