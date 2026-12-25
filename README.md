<picture>
  <source media="(max-width: 600px)" srcset="assets/readme/hero-mobile.png">
  <img src="assets/readme/hero.png" width="100%" alt="OMEP by Med Code Boss. One word or ten. Keep the meaning. A fictional left wrist finding is linked to its certainty.">
</picture>

**README** &nbsp; / &nbsp; [**Plugins**](PLUGINS.md) &nbsp; / &nbsp; [**T1–T10**](#semantic-system) &nbsp; / &nbsp; [**Rdactor**](rdactor/) &nbsp; / &nbsp; [Developer guide](docs/sdk.md) &nbsp; / &nbsp; [简体中文](README.zh-CN.md)

# Open Medical Expression Protocol (OMEP)

**Can a medical record keep every word and still get the answer wrong?**

A fictional patient has a **confirmed left wrist fracture** and a **possible right hand fracture**. Ask whether a hand fracture was confirmed. The word *confirmed* is right there in the record. It belongs to the wrist.

[![The OMEP example keeps the hand fracture open and shows the time and source of the finding.](assets/readme/omep-fracture.png)](https://openmedicalexpressionprotocol.com/demo/)

[**Ask another question**](https://openmedicalexpressionprotocol.com/demo/) · [Download the current ZIP](https://github.com/BrockStar3540/Open-Medical-Expression-Protocol/archive/refs/heads/main.zip) · [Project website](https://openmedicalexpressionprotocol.com/)

OMEP is a way for software to pass along **what was said, what it applies to and where it came from**. A developer can check those connections when a record moves between programs, changes language or becomes input for an AI system.

<a id="semantic-system"></a>

## The T1–T10 semantic system

Take **“The patient reports pain in the left knee.”** A word list can tell you that *pain* and *knee* appeared. The dictionary also gives each term a role, so the software can check how the pieces fit together.

[![T1 to T8 name the concepts. T9 links reported pain to the left knee. T10 traces those statements back to the example source.](assets/readme/semantic-system.svg)](docs/protocol.md#the-ten-semantic-categories)

- **T1–T8 classify the pieces.** [Pain](dictionary/pain.md) is an observation. [Knee](dictionary/knee.md) is anatomy. A record can use a category repeatedly or leave it empty.
- **T9 keeps the connections.** *Reported* describes the pain. *Left* describes the knee. The link between them says where the pain was reported. Move that link and the record says something different.
- **T10 keeps the trail.** You can trace even the link to an input field, source and release. “Unreviewed” tells you the source still needs checking.

[See the actual input](examples/expression.jsonl) · [Read the ten categories](docs/protocol.md) · [Compare two versions online](https://openmedicalexpressionprotocol.com/demo/lab.html)

## Who we are and why this is free

<img src="assets/readme/med-code-boss.png" alt="Med Code Boss" width="112" align="right">

We’re the team behind [Med Code Boss](https://medcodeboss.com/) at [BrockStar Media Corp.](https://brockstarmedia.com/). **Carl B. Brock** designed OMEP while we were building medical software. We kept coming back to small distinctions with big consequences. A prescription tells you what someone ordered. It leaves open whether anyone gave the dose.

We’re sharing the protocol and working examples because anyone building the next system should be able to check what survived the handoff. You can run the tools on your machine, inspect the code and show us a case we missed. No account, subscription or AI service is required.

## Free tools and paid integrations

| What you want to do | Where to start |
|---|---|
| See how an error slips through | [Swap two body sites](https://openmedicalexpressionprotocol.com/demo/lab.html) in a fictional record. |
| Look up an English name or identifier | [Search 574,120 IDs](#search-the-offline-english-medical-dictionary) from 12 source inventories. |
| Compare wording across languages | [Try the practice dictionary](https://openmedicalexpressionprotocol.com/demo/dictionary.html) or explore [18 language adapters](docs/plugins.md). |
| Exchange a structured record | [Run the same example in Python and JavaScript](docs/sdk.md). |
| Cover identifying details on an image | [Open Rdactor](https://rdactor.app/) or [run it locally](rdactor/). |
| Discuss data, hosting or help integrating a product | [Browse 21 optional paid integrations](PLUGINS.md#optional-paid-integrations) or [contact our team](https://brockstarmedia.com/contact). |

**Developer preview.** Use fictional records. The SDK takes structured input. The examples demonstrate how meaning travels. They cannot determine whether a clinical statement is true or authorize care or billing.

## Try it in a minute

Download and extract the ZIP. Open **index.html** and select **Swap the sites**. Watch what happens to the pain report when the body sites change places.

| Original | Received after the swap |
|---|---|
| Pain reported in the **left knee** | Pain reported in the **right elbow** |
| Pain denied in the **right elbow** | Pain denied in the **left knee** |

The vocabulary is identical. OMEP compares the links and flags the change for review. In the [protocol](docs/protocol.md), T1–T8 describe the parts, T9 connects them and T10 records the source and review status.

<details>
<summary><strong>See the comparison in Spanish with the English reference</strong></summary>

![The two body sites have traded places. The comparison holds the received record for review.](assets/readme/omep-links.png)

</details>

## Search the offline English medical dictionary

With Python 3.11 or later, open a terminal in the extracted folder and run the commands below.

~~~sh
python3 library.py --check
python3 library.py "heart"
python3 python-bot/browse.py
~~~

Open the local address the last command prints. Search by name or try the exact identifier `HGNC:1100`. Stop the server with Control-C. On macOS, you can also start it with `Open-Dictionary.command`.

The [English Medical Library](english-medical-library/) is a reference for names and identifiers. The smaller [practice dictionary](dictionary/README.md) lets you experiment with **29 English examples** and selected teaching labels in 17 other languages. Those labels need human review. The full library is English only. [Source credits and terms](english-medical-library/ATTRIBUTION.md)

<details>
<summary><strong>See why “administered” matters in the insulin example</strong></summary>

![The teaching dictionary displays insulin as administered, the English wording and the example source.](assets/readme/omep-dictionary.png)

</details>

## Try a local redaction

<img src="rdactor/rdactor-logo.png" alt="Rdactor by Med Code Boss" align="right" width="116">

**Rdactor is a free, standalone Med Code Boss tool.** Review a PNG or JPEG on your own device. Find text, draw a mask and inspect the copy before saving a new PNG. You can use Rdactor without the OMEP dictionary or embed its review interface in your application.

~~~sh
python3 rdactor/serve.py --port 0
~~~

[![A fictional bill in Rdactor with two identifying fields covered and service amounts left visible.](assets/readme/rdactor-mask.png)](https://rdactor.app/)

In this fictional bill, the reviewer covered two IDs and kept the charges visible. Check the whole image yourself, including handwriting and barcodes. Text detection can miss details.

[Open the app](https://rdactor.app/) · [Rdactor website](https://rdactor.com/) · [Build with Rdactor](rdactor/#embed-and-inspect) · [Application permission](LICENSES/application-exception.txt)

## When you need more

A team building a medication search box might start with a free name lookup. To connect a specific package to a label or a dated price, ask us about a separate integration.

| [<img src="assets/integrations/drug-identity.png" alt="" width="74"><br>Drug identity](https://medcodeboss.com/plugins/#drug-identity) | [<img src="assets/integrations/labels-approvals.png" alt="" width="74"><br>Labels and approvals](https://medcodeboss.com/plugins/#labels-approvals) | [<img src="assets/integrations/pharmacy-cost.png" alt="" width="74"><br>Pharmacy cost](https://medcodeboss.com/plugins/#pharmacy-cost) |
|:---:|:---:|:---:|
| Which package? | Which source document? | What date and unit? |

We also welcome inquiries about hosted OMEP, coding, coverage, claims, research and privacy tools. For example, [Pdactor](https://pdactor.com/) is a separate product for working with aliases across records. Confirm availability, data rights, price and technical fit with us before planning a project. Send a fictional example and leave out patient information.

[**See the plugin gallery**](PLUGINS.md) · [All integration details](docs/commercial.md) · [Hosting](https://openmedicalexpressionprotocol.app/) · [Talk to BrockStar Media](https://brockstarmedia.com/contact)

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

[Quick start](docs/quickstart.md) · [Integration guide](docs/integration.md) · [SDK examples](docs/sdk.md) · [Testing](docs/testing.md) · [Contributing](CONTRIBUTING.md)

## Credit and updates

Designed by **Carl B. Brock, BrockStar Media Corp. (2026).**

Copyright © 2026 Carl B. Brock, BrockStar Media Corp., for original project work. Third-party data and software retain their own notices.

[BrockStar Media](https://brockstarmedia.com/) · [Med Code Boss](https://medcodeboss.com/) · [GitHub updates](https://github.com/BrockStar3540/Open-Medical-Expression-Protocol/commits/main/) · [Citation](CITATION.cff) · [Licensing](LICENSING.md) · [Notices](NOTICE)
