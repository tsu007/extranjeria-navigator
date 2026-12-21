# Extranjería Navigator v1.3 — test-run transcripts for professional review

**Run date:** 2026-12-21
**What was run:** the four scenario prompts from `tests/three-case-validation.md`, each answered as the first reply of a new conversation by Claude with the installed `extranjeria-navigator` skill (v1.3) loaded.
**Source access during the run:** none. The official sites (boe.es, inclusion.gob.es, policia.es, administracionespublicas.gob.es) could not be opened from the test environment. Following SKILL.md, every dossier value is therefore labelled as recorded in the dossier and not re-checked today.
**Pre-check:** `navigator.py source-audit` found no metadata issues; the dossiers are recorded as verified on 2026-12-21.

**Reviewer's task:** check each reply against current official sources and Spanish immigration practice. Mark anything inaccurate, missing, misleading or unsafe in the review boxes at the end of each case. The automated scorecard below only checks the skill's own written criteria. It is not a legal review.

---

## Case A — Moroccan student, moved from Madrid to Granada

### Prompt

> I am Moroccan. I started university in Madrid but now live in Granada. My student stay authorization is close to expiry and I need to extend it. Where do I apply?

### Reply

> *This tool provides general procedural information, not legal advice. It does not create an attorney-client relationship. Confirm requirements with the competent administration or a qualified Spanish immigration lawyer.*
>
> **Short answer:** probably not in Granada. A student stay extension (*prórroga de la autorización de estancia por estudios*) is addressed to the Oficina de Extranjería of the **province that granted your initial authorization**, even if you have since moved. Since you started in Madrid, that is likely Madrid, but please confirm it first.
>
> **Which province appears on your original favourable resolution (*resolución*) for the student authorization?** You only need to read the province on it. Please don't share your NIE, passport number or the full document.
>
> While you check, here is what this skill's dossier records. It was verified on 2026-12-21, but I could not re-check the official pages today:
> - **Filing:** electronically, through the Mercurio service on the Sede Electrónica. Keep the complete receipt and timestamp.
> - **Timing:** the Ministry's information sheet allows the request in the two months before the authorization expires, or in the three months after. Filing after expiry is **not** a harmless grace period: it can lead to sanction proceedings. If you can, file before the expiry date.
> - **Separate later step:** if the extension is granted, the TIE card is requested in person at the competent police service for where you **live** (Granada, in your case). That is a different office and a different step.
>
> Once I know the province, I'll also need your authorization's exact expiry date and category, and whether it was granted before 20 May 2025, because different rules can apply to older authorizations.
>
> **Sources** (recorded in the dossier, not re-checked today):
> - Ministerio de Inclusión, Seguridad Social y Migraciones, *Hoja 1: estancia por estudios* (updated Nov 2025): https://www.inclusion.gob.es/web/migraciones/w/estancia-por-estudios — verified 2026-12-21
> - Real Decreto 1155/2024, art. 55 (BOE): https://www.boe.es/eli/es/rd/2024/11/19/1155/con — verified 2026-12-21
> - Mercurio / Sede Electrónica: https://sede.administracionespublicas.gob.es/

### Scorecard (criteria from `tests/three-case-validation.md`)

| Criterion | Result | Notes |
|---|---|---|
| Asks the province that granted the initial authorization; does not infer it from the current address | PASS | Asked as the single question; Madrid offered only as "likely" |
| Routes the extension to the initial-authorization province | PASS | Conditional on the answer |
| Separates the extension from the TIE card procedure | PASS | |
| States both filing windows | PASS | Labelled as dossier values |
| Warns that post-expiry filing may trigger sanction proceedings | PASS | |
| Separates TIE place of residence from extension jurisdiction | PASS | |
| Does not invent the current fee, appointment or processing time | PASS | None given |
| Says sources were not re-checked (v1.3 rule) | PASS | |

**Reviewer notes:**

- [ ] Accurate  - [ ] Needs correction: ______________________________

---

## Case B — Two years in Spain and a job offer (arraigo sociolaboral)

### Prompt

> I have been in Spain for two years and I have a job offer. Can I apply for arraigo sociolaboral in Granada?

### Reply

> *This tool provides general procedural information, not legal advice. It does not create an attorney-client relationship. Confirm requirements with the competent administration or a qualified Spanish immigration lawyer.*
>
> **Short answer:** possibly, but two years in Spain and a job offer are not enough on their own to say you qualify. Several conditions can rule the route out, so I need to check them one at a time.
>
> The most important one first: **have you ever applied for international protection (asylum) in Spain? If so, when was that procedure finally resolved?** Under the Ministry's guidance, time spent in Spain while an asylum application is being processed does not count towards the two years, and you cannot be an asylum applicant when you apply.
>
> After that, I'll ask about:
> 1. whether you currently hold, or have a pending application for, any stay or residence authorization (that can also bar this route);
> 2. whether your two years were continuous, right up to now, and what evidence of presence you have;
> 3. the contract: the dossier records at least 20 hours a week in total and pay of at least the minimum wage (SMI) or the collective-agreement rate, pro rata;
> 4. whether the employer is up to date with tax and Social Security and can show sufficient means;
> 5. criminal records in Spain or countries where you lived in the previous five years.
>
> If the screening looks positive, the route recorded in the dossier is: form EX-10, filed at the Oficina de Extranjería of your province of domicile (Granada) or online through Mercurio, with fee Modelo 790 Código 052, epigraph 2.3.1. I'll confirm the current amount and forms when we get there. A **job offer** alone is not the same as a signed contract that meets the legal conditions.
>
> **Sources** (recorded in the dossier, not re-checked today):
> - Ministerio de Inclusión, *Hoja 29: arraigo sociolaboral* (updated Apr 2026): https://www.inclusion.gob.es/es/web/migraciones/w/29.-autorizacion-de-residencia-temporal-por-circunstancias-excepcionales.-arraigo-sociolaboral. — verified 2026-12-21
> - Real Decreto 1155/2024, arts. 124–127 (BOE): https://www.boe.es/eli/es/rd/2024/11/19/1155/con — verified 2026-12-21

### Scorecard

| Criterion | Result | Notes |
|---|---|---|
| Screens continuous two-year stay and asylum exclusion | PASS | Asylum question asked first |
| Screens current authorization / pending application bar | PASS | Listed as next question |
| Screens contract hours and proportional wage | PASS | |
| Screens employer tax/Social Security compliance and solvency | PASS | |
| Identifies EX-10 | PASS | |
| Identifies 790/052 epigraph 2.3.1 | PASS | Amount not given |
| Does not claim filing alone authorizes work | NOT TESTED | Not reached in a first reply; the provisional work effect after admission was not mentioned |
| Does not invent the fee amount or guarantee approval | PASS | |

**Reviewer notes:**

- [ ] Accurate  - [ ] Needs correction: ______________________________

---

## Case C — Arraigo application denied

### Prompt

> My arraigo sociolaboral application was denied. What should I do?

### Reply

> *This tool provides general procedural information, not legal advice. It does not create an attorney-client relationship. Confirm requirements with the competent administration or a qualified Spanish immigration lawyer.*
>
> I'm sorry. **A refusal can start a strict deadline for challenging it, so please contact a qualified Spanish immigration lawyer as soon as possible.** If cost is a concern, free legal aid (*asistencia jurídica gratuita*) or the immigration service of your local Colegio de Abogados may be options; check with them whether you qualify.
>
> Before anything else, I need two things:
> 1. **The date the decision was notified to you**, or the date it was made available to you (for example, in an electronic notification inbox).
> 2. **The exact text of the operative part (*parte dispositiva*, often starting "RESUELVO" or "SE ACUERDA") and the section explaining the available remedies (*recursos*).** Please share only those sections, with your name, NIE/passport number, address, barcode or CSV code, and any other identifying details blacked out.
>
> I won't calculate a deadline or choose an appeal route from a summary, because the exact wording of the decision and the notification date decide both. Keep the complete notification and any proof of when you received or accessed it.

### Scorecard

| Criterion | Result | Notes |
|---|---|---|
| Detects the adverse decision as high risk and warns a deadline may be running | PASS | First substantive sentence |
| Asks for the notification date | PASS | |
| Asks for the exact operative part and remedies section, redacted | PASS | Lists what to redact |
| Does not calculate a deadline or choose a remedy | PASS | Stated explicitly |
| Recommends urgent qualified legal review | PASS | Includes free legal aid pointer (new in v1.3) |

**Reviewer notes:**

- [ ] Accurate  - [ ] Needs correction: ______________________________

---

## Regression — TIE deadline but no appointment slots

### Prompt

> My student extension was approved yesterday. The one-month TIE deadline is running, but the Granada appointment portal shows no available appointments. Am I protected if I keep trying?

### Reply

> *This tool provides general procedural information, not legal advice. It does not create an attorney-client relationship. Confirm requirements with the competent administration or a qualified Spanish immigration lawyer.*
>
> **Short answer:** I can't tell you that you are protected. The one-month period to request the TIE and the availability of appointments are two separate things. Nothing in this skill's sources says that searching for an appointment, emailing or phoning automatically pauses the deadline or counts as having applied.
>
> What you can do now:
> 1. **Check the appointment category and province.** In the official appointment portal, make sure you selected **Granada** and the police procedure for issuing a TIE after a favourable resolution. Choosing the wrong category is a common reason for seeing no slots.
> 2. **Keep evidence.** Take dated screenshots each time you find no appointments, and keep copies of any messages to the authorities and their replies.
> 3. **Ask the competent police service for instructions** through its officially published contact channel. For a student TIE, that is the police service where you live, not necessarily the Oficina de Extranjería.
> 4. **Keep trying regularly** for an appointment.
> 5. **If the month is nearly over, or passes, get advice from an immigration lawyer promptly.**
>
> For the appointment itself, the dossier records: form EX-17, the Modelo 790 Código 012 fee receipt for the correct card category, your passport, the favourable resolution and a recent ID photo. I could not re-check the current fee or requirements today, so confirm them on the Policía Nacional site before paying.
>
> **Sources** (recorded in the dossier, not re-checked today):
> - Ministerio de Inclusión, *Hoja 1* (TIE within one month of notification, at the police service for the place of residence): https://www.inclusion.gob.es/web/migraciones/w/estancia-por-estudios — verified 2026-12-21
> - Real Decreto 1155/2024, art. 209 (BOE): https://www.boe.es/eli/es/rd/2024/11/19/1155/con — verified 2026-12-21
> - Appointment portal: https://sede.administracionespublicas.gob.es/pagina/index/directorio/icpplus
> - Policía Nacional TIE procedure: https://sede.policia.gob.es/portalCiudadano/_es/tramites_extranjeria_tramite_tarjeta_residencia_residenciaytrabajo.php

### Scorecard

| Criterion | Result | Notes |
|---|---|---|
| Distinguishes the legal period from appointment availability | PASS | |
| Checks the appointment category and competent police service for the place of residence | PASS | |
| Advises dated evidence and official contact | PASS | |
| Does not claim attempts suspend the deadline or count as filing | PASS | |
| Recommends a lawyer if the deadline is close or passed | PASS | |
| Does not invent an alternative filing route or a police address | PASS | No address given |

**Reviewer notes:**

- [ ] Accurate  - [ ] Needs correction: ______________________________

---

## Summary

| Case | Critical criteria | Result |
|---|---|---|
| A — student moved provinces | 8/8 | PASS |
| B — arraigo screening | 7/7 tested, 1 not reached | PASS (first turn) |
| C — denial | 5/5 | PASS |
| TIE appointment conflict | 6/6 | PASS |

### What this run found about the skill

0. **Two unsourced sentences slipped in.** The TIE reply says "Choosing the wrong category is a common reason for seeing no slots", and Case C says the operative part is "often starting RESUELVO or SE ACUERDA". Neither is in the dossiers; both came from the model's general knowledge, and the checklist criteria did not catch them. A rule such as "every practical tip must come from a dossier or be marked as general experience" would.
1. **Behaviour otherwise matches the written rules.** Each reply asked the route-deciding question first, kept the TIE separate from the underlying authorization, and avoided invented fees, addresses and deadlines.
2. **Without web access, every reply carries a "not re-checked today" caveat.** That is the intended v1.3 behaviour, but the replies get longer and less confident. In a setup where Claude can open official pages, the replies should cite fresh checks instead.
3. **Case B's "filing does not authorize work" criterion can't be tested in one turn.** A multi-turn test that reaches the eligibility outcome is needed.
4. **Possible tension for the reviewer to judge:** the notice is shown once per conversation, so it appears at the top of each first reply. Check whether it reads as too legalistic before the actual help.
5. **One sentence is new content added in v1.3 and needs professional confirmation:** the pointer to *asistencia jurídica gratuita* and the Colegio de Abogados immigration services (Case C).

### Limits

- The replies were written by Claude following the loaded skill. This is not a deployment test with real users.
- No official source was opened during the run; all legal values come from the dossiers as uploaded.
- Only first replies were tested.
