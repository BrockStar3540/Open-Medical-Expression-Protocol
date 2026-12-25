# Compare a medical bill with an explanation of benefits in a patient portal

A developer building a portal might need to mask a bill image, compare two amounts or explain which coverage rule applied. These are three different jobs. This walkthrough uses a fictional bill and an explanation of benefits (EOB).

## Start with the free image tool

Open [Rdactor](../rdactor/) locally. On a made-up statement, mask the name and member ID, export the image and inspect every visible area. Keep real bills and identifiers out of examples and support requests. Image masking alone cannot certify de-identification.

## Design a bill review handoff

Suppose the bill shows **$75** and the EOB shows **$45** as the patient’s responsibility. First confirm the service, date and line match. If they do, the difference is **$30**. That difference is a reason to ask a question. It does not prove a billing error.

| What the user needs | What your app could show | Where to start |
| --- | --- | --- |
| Hide visible details on an image | An inspected export | [Free Rdactor](../rdactor/) |
| Compare the statement and the EOB | “What accounts for the $30 difference?” with both amounts visible | [Wrong Code](https://medcodeboss.com/plugins/#wrong-code) |
| Review the payer rule for that date | Policy title, version, effective dates, criteria and source | [Patient coverage policy lookup](https://medcodeboss.com/plugins/#policy-lookup) |
| Replace identifying fields across supported records | A locally controlled mapping and a review step before sharing | [Pdactor](https://medcodeboss.com/plugins/#pdactor) |

A public policy cannot establish an individual’s coverage or final liability. Keep human review separate from claim changes. For background, see [CMS guidance on health care payment and remittance advice](https://www.cms.gov/medicare/coding-billing/electronic-billing/health-care-payment-remittance-advice).

## Ask for an embedded integration

[Select Wrong Code and coverage policy lookup together](https://brockstarmedia.com/contact). Keep only the services you want. Submit the access form using a work email and keep your reference number. You can also [contact the team directly](https://brockstarmedia.com/contact).

> We’re building a patient portal. We want to compare matched bill and EOB lines, then show the dated policy source. Can we embed this in our existing application? Please confirm supported inputs, review steps, pricing and licensing.

You can use the services independently of OMEP, subject to availability and an agreement. Keep patient information out of the request.

[Compare all 21 integrations](commercial.md) · [Explore the free protocol](../README.md)
