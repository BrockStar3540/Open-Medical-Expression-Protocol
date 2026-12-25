# OMEP licensing

Copyright © 2026 Carl B. Brock, BrockStar Media Corp., for original project work. Each component carries its own terms. Repository visibility controls access on GitHub. It does not add restrictions to those terms.

| Component | Applicable terms |
|---|---|
| English library command and local search interface | [GNU AGPL version 3 only](LICENSE) with the [OMEP application permission](LICENSES/application-exception.txt) |
| [Rdactor](rdactor/) application, loader and local server | Same AGPL terms and application permission, excluding the third-party files below |
| [OCR runtime](rdactor/ocr-engine/7.0.0/NOTICE.txt) and English model | Original third-party terms. Preserve the notices, [versions and upstream source references](rdactor/ocr-engine/7.0.0/VENDOR.json). The local worker wrapper is part of Rdactor. |
| SDKs in `omep_dictionary/` and `js/`, language plugin folders, original teaching packs, dictionary browser, protocol specification, schemas, examples, SDK tooling, documentation and existing supporting code | [MIT](LICENSES/MIT.txt). The root Python and npm packages are SDK packages. The earlier MIT grant stays intact. |
| [English publisher names and identifiers](english-medical-library/ATTRIBUTION.md) | Publisher terms by source, including CC BY 4.0, CC BY 3.0 and CC0. See the [name inventory](english-medical-library/sources.json) and [credits](english-medical-library/ATTRIBUTION.md). Preserve the attribution, release, license links and change notices. |
| Original selection of publisher names and IDs included in this edition | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Carl B. Brock, BrockStar Media Corp., identify the edition and describe changes. This grant applies only to original contributions. |
| Hosted OMEP, Pdactor, Cell Deployed, Med Code Boss and commercial data services | [Separate commercial terms](docs/commercial.md). The implementation, access keys and licensed mappings are outside this distribution. |

## Build an application

An independent application can use the documented integration interfaces under its own license, including a proprietary license. The [section 7 permission](LICENSES/application-exception.txt) defines the boundary. It also allows shipping the unmodified programs as separate components, subject to each component's terms.

If you modify an AGPL component and users interact with your modified version over a network, offer those users the corresponding source at no charge as described in section 13. Distribution can also require source and notices. These licenses allow commercial use. Neither a free installation nor a paid subscription transfers rights in third-party data or grants permission to imply endorsement.

## Packaging and credit

The license text in [LICENSE](LICENSE) is the unmodified GNU AGPLv3. Keep the application permission and notices with this edition. The SDK packages identify MIT independently. A separate commercial license applies only to specifically designated commercial material under an agreement with the rights holder. There are no enterprise-only source files in this checkout.
