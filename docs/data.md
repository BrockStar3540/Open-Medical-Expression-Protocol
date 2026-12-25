# What can travel with OMEP?

The dictionary SDKs and teaching packs retain MIT terms. The OMEP Python bot and Rdactor use AGPLv3 with an application permission. See the [component licenses](../LICENSING.md). Keep applicable notices with each distribution.

## External data

The checkout includes a [preferred name and ID edition](../english-medical-library/) with separate publisher credits. The full publisher edition retains source-specific terms for identifiers, readings and explanations. See the credits included in the English Medical Library.

| Input | Treatment |
|---|---|
| Preferred identifiers and names | Distribute by original source. Include source version, license, attribution, download link and transformation notes. |
| Written definitions, translations, examples and synonyms | Check the origin of each field. Preserve copyright notices, credits, scope and change history. Keep unverified imports out of releases. |
| Chemical and scientific designations | Preserve exact spelling, identifiers, stereochemistry, units and charge. A shared formula alone cannot select an identity. |
| External mappings and proprietary code systems | Require separate rights for every linked inventory. An open vocabulary does not grant rights to those targets. |
| Private research, internal rules, user data and patient information | Exclude from this repository, examples, build logs and issue attachments. |

Creative Commons attribution licenses permit reuse subject to their terms. Consult the original license and source conditions, including [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) and [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Check exclusions even when a publisher uses a public-domain dedication. For example, [openFDA](https://open.fda.gov/terms/) distinguishes contributed material.

## Keep releases reproducible

1. Start from a publisher's original download. Record its checksum and edition.
2. Keep the preferred name with the publisher ID. Screen for retired terms, changed wording and identifiers belonging to other inventories.
3. Build each release from explicitly included fields. Put each source in its own file with attribution. Compare the complete output with the approved input.
4. Use the [translation review process](testing.md) for each language separately. Keep the English record unchanged when wording is revised.
5. Publish only after reviewing the release inventory, notices, known gaps and intended uses. Never describe software test counts as translation accuracy.
