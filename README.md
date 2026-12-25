<picture>
  <source media="(max-width: 600px)" srcset="assets/readme/hero-mobile.png">
  <img src="assets/readme/hero.png" width="100%" alt="OMEP by Med Code Boss. One word or ten. Keep the meaning. A fictional left wrist finding is linked to its certainty.">
</picture>

# Open Medical Expression Protocol

**OMEP** keeps the body site, certainty and source attached to each clinical finding as it moves between applications. Run the free Python and JavaScript tools locally.

[Search the library](#search-the-offline-english-medical-dictionary) · [Try the SDKs](docs/sdk.md) · [Review an image](rdactor/) · [Browse integrations](docs/commercial.md)

[OMEP website](https://openmedicalexpressionprotocol.com/) · [Try the demo](https://openmedicalexpressionprotocol.com/demo/) · [Rdactor](https://rdactor.com/) · [Open Rdactor](https://rdactor.app/) · [Hosting inquiries](https://openmedicalexpressionprotocol.app/)

## Free tools and paid integrations

| Free download | What to try |
|---|---|
| English Medical Library | Look up publisher identifiers and preferred names from 12 sources. |
| Python and JavaScript SDKs | Exchange structured statements and follow a qualifier back to its source. |
| Offline dictionary | Open `dictionary.html` for 29 fictional teaching examples. |
| Rdactor | Mask identifying details in a local PNG or JPEG. Review any uncovered lines before saving a copy. |

Open `index.html` in the extracted folder for a local demonstration. Language contributors can start with the [18 language folders](docs/plugins.md). English has example content. The other 17 are contribution templates without translated entries.

**Optional integrations** are offered separately. Ask about availability, pricing and support for a specific use case. All free tools run without a paid account.

[Med Code Boss](https://medcodeboss.com/) · [All 21 paid integrations](https://medcodeboss.com/plugins/) · [Language catalog](https://medcodeboss.com/plugins/#languages) · [Pdactor](https://pdactor.com/) · [Cell Deployed](https://celldeployed.com/) · [CareForm](https://careform.app/) · [Wrong Code](https://wrongcode.app/) · [Contact the team](https://brockstarmedia.com/contact)

## Search the offline English medical dictionary

With Python 3.11 or later, run these commands from the extracted folder.

~~~sh
python3 library.py --check
python3 library.py "heart"
python3 python-bot/browse.py
~~~

The browser opens a local page for **574,120 IDs from 12 publishers**. Search by name or paste an ID like `HGNC:1100`. On macOS you can also use `Open-Dictionary.command`. Press Control-C in the terminal when finished. [Publisher credits](english-medical-library/ATTRIBUTION.md)

## Try a local redaction

~~~sh
python3 rdactor/serve.py --port 0
~~~

Open the local address printed by the server. Use a fictional image, cover identifying details and review the result. Text detection can miss details. Review the entire image before sharing it.

<!-- OMEP:BEGIN DICTIONARY -->
## Try the English dictionary

**Look up a term here.** Expand an example, or press <kbd>t</kbd> on the repository home page and type `headache` to find its entry.

<details>
<summary><strong>asthma</strong> &nbsp; · &nbsp; T2 · Pathology</summary>

**English control** &nbsp; An airway condition in which breathing can become difficult.

| Expression | T9 · What changes |
|---|---|
| suspected: asthma | Suspected, without confirmation. |
| confirmed: asthma | Recorded as confirmed. |

[All qualifications and T10 evidence](dictionary/asthma.md)

</details>

<details>
<summary><strong>knee</strong> &nbsp; · &nbsp; T1 · Anatomy</summary>

**English control** &nbsp; The joint between the thigh and lower leg.

| Expression | T9 · What changes |
|---|---|
| left: knee | Left side only. |
| right: knee | Right side only. |

[All qualifications and T10 evidence](dictionary/knee.md)

</details>

<details>
<summary><strong>insulin</strong> &nbsp; · &nbsp; T5 · Substance</summary>

**English control** &nbsp; Insulin, with no particular preparation specified.

| Expression | T9 · What changes |
|---|---|
| prescribed: insulin | Prescribed. Administration is unspecified. |
| administered: insulin | Recorded as given. |

[All qualifications and T10 evidence](dictionary/insulin.md)

</details>

<details>
<summary><strong>Browse all 29 practice terms by category</strong></summary>

| Category | Select a term |
|---|---|
| T1 · Anatomy | [elbow](dictionary/elbow.md) · [heart](dictionary/heart.md) · [kidney](dictionary/kidney.md) · [knee](dictionary/knee.md) |
| T2 · Pathology | [appendicitis](dictionary/appendicitis.md) · [asthma](dictionary/asthma.md) · [influenza](dictionary/influenza.md) · [migraine](dictionary/migraine.md) · [pneumonia](dictionary/pneumonia.md) · [tuberculosis](dictionary/tuberculosis.md) |
| T3 · Observation | [cough](dictionary/cough.md) · [headache](dictionary/headache.md) · [pain](dictionary/pain.md) |
| T4 · Intervention | [blood transfusion](dictionary/blood-transfusion.md) · [electrocardiography](dictionary/electrocardiography.md) |
| T5 · Substance | [amoxicillin](dictionary/amoxicillin.md) · [ibuprofen](dictionary/ibuprofen.md) · [insulin](dictionary/insulin.md) · [metformin](dictionary/metformin.md) |
| T6 · Technology | [infusion pump](dictionary/infusion-pump.md) · [syringe](dictionary/syringe.md) · [wheelchair](dictionary/wheelchair.md) |
| T7 · Context | [home care](dictionary/home-care.md) · [outpatient care](dictionary/outpatient-care.md) |
| T8 · Biological entity | [erythrocyte](dictionary/erythrocyte.md) · [Escherichia coli](dictionary/e-coli.md) · [neuron](dictionary/neuron.md) · [Staphylococcus aureus](dictionary/s-aureus.md) · [T cell](dictionary/t-cell.md) |

T9 links each qualifier to the term it modifies. T10 records the source and review status.

</details>

[**Open interactive search**](dictionary.html) &nbsp; · &nbsp; [How to open it](docs/try-dictionary.md) &nbsp; · &nbsp; [A–Z index](dictionary/README.md) &nbsp; · &nbsp; [English plugin](english-dictionary-pluggin/)

The interactive preview has 29 unreviewed English examples. Search 574,120 publisher IDs in the separate [local library](english-medical-library/). No patient information is needed.
<!-- OMEP:END DICTIONARY -->

## Start with English

Read the [protocol](docs/protocol.md), [quick start](docs/quickstart.md) and [SDK examples](docs/sdk.md). The SDK accepts structured input. This preview cannot interpret arbitrary medical notes or authorize care or billing.

[Licensing](LICENSING.md) · [Testing](docs/testing.md) · [Contributing](CONTRIBUTING.md) · [BrockStar Media](https://brockstarmedia.com/)
