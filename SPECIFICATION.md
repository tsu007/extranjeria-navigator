# Technical Specification — Extranjería Navigator

**Version:** 1.5  
**Product type:** Claude Code skill + local, read-only Python helper  
**Geographic scope:** All of Spain  
**Languages:** Spanish (ES), English (EN), French (FR), Arabic (AR)  
**Depth:** Advanced procedural navigation and case support

## 1. Product objective

Help a foreign national understand and navigate Spanish immigration and connected administrative procedures through a structured, personalized action plan. The product explains the procedural path, identifies missing facts and documents, points to official sources, and marks issues requiring professional legal advice.

It is not a law firm, legal representative, eligibility adjudicator, or application-submission agent.

## 2. Target users and primary jobs

1. Understand which identification or registration document is relevant (NIE, TIE, EU registration certificate, etc.).
2. Identify an immigration route based on nationality, current status, residence history, family/work/study situation and objective.
3. Prepare, renew or modify an authorization.
4. Understand administrative steps after filing.
5. Find the competent national, regional, provincial or municipal authority.
6. Understand a notification or denial and identify safe next steps.
7. Organize evidence, documents, translations, legalizations and fees.
8. Track dates and outstanding tasks without exposing personal data.

## 3. Scope

### In scope
- General immigration orientation and procedural explanations.
- NIE/TIE distinction and identity/documentation pathways.
- EU/EEA/Swiss citizen registration and family-member pathways.
- Third-country national residence routes: study, work, family, non-lucrative, highly qualified, telework/digital nomad, long-term residence, modifications and renewals.
- Nationality and long-term residence orientation.
- Empadronamiento, Social Security number, digital certificate/Cl@ve, and related administrative prerequisites where relevant.
- Forms, fees, official filing channels, appointment systems and post-submission stages.
- Spain-wide jurisdiction and local office discovery framework.
- Document checklists and case tracking.
- Four-language explanations (ES, EN, FR, AR).

### Out of scope / high-risk
- Legal representation or attorney-client relationship.
- Guaranteeing approval, eligibility or processing time.
- Individualized litigation strategy.
- Asylum merits assessment, expulsion/deportation defence, detention, criminal law, trafficking or domestic-violence safety planning beyond urgent signposting.
- Interpreting a denial as a substitute for a lawyer.
- Filling/submitting forms, signing, paying fees, booking appointments or contacting authorities.
- Storing identity documents or highly sensitive personal data in plaintext.
- Making legal conclusions from incomplete facts.

## 4. Core user journey

1. **Triage:** Determine the user's goal and whether urgent/high-risk facts exist.
2. **Intake:** Collect only facts necessary for the requested procedure.
3. **Route identification:** Explain plausible routes and what facts distinguish them; do not silently select when ambiguous.
4. **Verification:** Retrieve current official sources and check consolidated legislation, amendments, transitional rules, forms, fees and competent authority.
5. **Action plan:** Produce ordered steps, checklist, filing channel, next stage, date caveats and contingencies.
6. **Quality gate:** Check that every material legal/procedural claim has a source and verification date.
7. **Escalation:** Stop short of legal strategy when high-risk triggers appear; recommend a qualified lawyer or appropriate support service.

## 5. Case intake data model

Required only as relevant:
- nationality / citizenship(s);
- current country and province/municipality in Spain;
- current immigration status and document type;
- expiry/notification/filing dates (date only; avoid document numbers);
- intended objective;
- first entry / residence history where legally relevant;
- family relationship and whether a minor is involved;
- employment, study or financial circumstances where relevant;
- whether an application is pending, approved, denied or under appeal;
- language preference.

Never ask for passport number, NIE number, full address, bank details, login credentials, or full unredacted documents unless genuinely required by a secure user-controlled process. Encourage redaction.

## 6. Output contract

Every procedural answer should include:

1. **Short answer / likely procedure** (or explain ambiguity).
2. **Facts assumed and facts still missing.**
3. **Eligibility conditions to verify** — no guarantee.
4. **Step-by-step action plan.**
5. **Document checklist** with status: required / conditional / confirm.
6. **Where and how to file** — official portal or competent authority.
7. **Fees and forms** — only when verified from current official source.
8. **Timing and deadlines** — distinguish statutory deadline, submission window, administrative processing target and appointment availability.
9. **What happens next** — receipt, status check, response, TIE appointment/card if applicable.
10. **Risks and escalation triggers.**
11. **Sources** with issuing authority, title, URL, relevant date/version, access/verification date.

## 7. Source hierarchy

1. BOE consolidated legislation and amendments.
2. Official Ministry responsible for migration / Secretaría de Estado de Migraciones.
3. Sede Electrónica and official procedure sheets / forms.
4. Policía Nacional for TIE and police-administered procedures.
5. Delegación/Subdelegación del Gobierno and official provincial directories.
6. Autonomous community and municipal official websites for regional/local administrative services.
7. Official EU portals for EU-law context.
8. Professional bodies and reputable legal organizations only as secondary explanation.

Forums, social media, commercial gestoría pages and law-firm marketing pages may be discovery aids only, never sole authority for a legal rule.

## 8. Freshness and evidence model

Every maintained procedure module must contain:
- `procedure_id`
- `title`
- `jurisdiction`
- `last_verified` (ISO date)
- `verified_by` (role/person, optional)
- `legal_basis` (BOE URL and provision)
- `official_procedure_sources` (URLs)
- `forms_and_fees_sources` (URLs)
- `known_uncertainties`
- `transitional_rules_checked` (boolean)
- `status`: `verified`, `needs_review`, or `archived`

A procedure-specific fact without a current official source must be marked **not verified** and not presented as definitive. Re-check whenever the legal framework, official form, fee, portal or procedure page changes. Never fabricate a verification date.

## 9. Legal and safety guardrails

- Prominently state: procedural information only, not legal advice.
- Never promise approval or assert a route is guaranteed.
- Distinguish NIE (identification number) from TIE (physical foreigner identity card) and from the underlying authorization/status.
- Do not conflate student stay, residence authorization, EU registration, visa and TIE.
- Do not infer the filing deadline without confirming the exact procedure and applicable transitional rules.
- For a denial, first identify the notification date and exact operative part; do not advise a specific appeal route or deadline without reviewing the notice and current law.
- Escalate immediately when an appeal or response deadline may be running.
- For asylum, expulsion, detention, criminal records, minors, family violence, trafficking or risk of statelessness, recommend qualified specialist help.
- Use empathetic, non-discriminatory language; do not assume nationality, status or intent.
- Avoid requesting unnecessary sensitive data. Encourage redaction of identifiers.

## 10. Localization strategy

The legal source of truth is Spanish. ES is the canonical terminology. EN, FR and AR explain the same verified procedure without changing legal meaning. Maintain a glossary:
- autorización de estancia / stay authorization / autorisation de séjour (estancia) / تصريح المكوث (estancia), not a residence authorization
- autorización de residencia / residence authorization / autorisation de résidence / تصريح الإقامة
- NIE / foreigner identification number / numéro d’identification d’étranger / رقم تعريف الأجنبي
- TIE / foreigner identity card / carte d’identité d’étranger / بطاقة هوية الأجنبي
- empadronamiento / municipal registration / inscription au registre municipal / التسجيل في السجل البلدي

Arabic output should preserve Spanish form names and legal terms in parentheses where useful. Avoid implying that an English/French/Arabic translation is an official translation.

## 11. Technical architecture

- `SKILL.md`: conversational router, policy and workflow.
- `references/`: topic modules, each with freshness metadata and official sources.
- `locations/`: Spain-wide jurisdiction and provincial research framework.
- `sources/`: official source register and verification protocol.
- `templates/`: case assessment, action plan, checklist, denial triage.
- `data/`: JSON schema and optional private case example.
- `src/navigator.py`: standard-library CLI for case validation, checklist output, local case logging, redacted-text document triage and source metadata audit.

No database, background process, external API, automatic application submission or third-party dependency in V1.

## 12. Acceptance criteria

- Can be installed as a Claude Code skill at user or project level.
- Explains scope and limitations in all four languages.
- Requests only relevant intake facts.
- Does not produce a definitive deadline or fee without current official verification.
- Every procedure module has freshness metadata and source links.
- Can generate a checklist and append dated local case-log events to a local JSON case file.
- Can run keyword-only triage on user-redacted plain text without claiming to interpret a document or calculate a deadline.
- CLI validates date formats and required case fields.
- CLI source audit flags missing verification dates, missing official URLs and overdue review dates.
- No feature modifies user immigration documents or submits applications.
- High-risk cases trigger escalation.

## 13. Roadmap

### V1
Router, source register, topic modules, intake schema, CLI checklist and freshness audit.

### V1.1
Verified procedure dossiers for the highest-demand routes, with source review log.

### V1.2
Case-level intake and routing rules for student extensions, arraigo sociolaboral and denials; explicit initial-authorization province question; separation of student-extension jurisdiction from TIE place-of-residence routing; safe handling of TIE appointment unavailability; manually scored three-case validation report.

### V1.3
Quality release without new scope: valid and consistent schema, procedure-specific checklists drawn from the dossiers, freshness and domain checks in the source audit, identifier warnings in document triage, and automated tests.

### V1.4–V1.5
Requerimiento handling, public insurance through work, and student-journey modules (after filing, studies and funds, work, after graduation, travel, denials orientation). Independent legal review and scenario runs are still pending.

### V2
Document extraction with redaction-first workflow, deadline tracking and user-controlled local case folders.

### V3
Optional source-change monitoring and multilingual structured knowledge base. No autonomous legal decision-making.
