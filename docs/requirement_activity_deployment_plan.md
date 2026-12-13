# Requirement-Related Activity Documentation: Official Application Deployment & SLU Campus Rollout Plan

**Course:** CSE 30 – CS Special Topics (Natural Language Processing)  
**Institution:** Department of Computer Science (SAMCIS), Saint Louis University, Baguio City  
**Group:** Group 2 – AiNomally (John Andrew Angcaway, Earold Jan Delin, Keith Russel Hernandez, Chaze Ezkys M. Rodriguez, Erick James Sibayan)  
**Class Code & Schedule:** 9712 (01:30–03:00 MTh)  
**Instructor:** Prof. Dalos D. Miguel  
**Date Prepared:** December 14, 2026

---

## 1. Concise Description of the Requirement-Related Activity

Our group's target requirement-related activity is the **Official Application Deployment and SLU Campus Rollout** of the **SLU eGovernance Multilingual Student Support Chatbot & Cordillera Administrative Region (CAR) Electronic Lexicon**. The web application provides Saint Louis University students with immediate, policy-grounded answers across **52 verified SLU Student Handbook and URO provisions** spanning **10 operational domains** (including undergraduate Latin honors GWA requirements, voluntary dropping vs. permanent 20% Failure Due to Absences, internal shifting & qualifying exams, TOR/COG credentials, exam permits, tuition/promissory notes, campus clinic/CCW, and libraries/labs) in **English, Taglish, Ilocano (`ilo`), Northern Kankanaey (`kne`), and Ibaloi (`ibl`)** powered by a **176-entry CAR/SLU electronic lexicon** and a **95.43% Macro F1 Linear SVM hybrid ranker** (`98.6%` Top-1 accuracy on `75` strictly unseen queries, `100.0%` out-of-domain rejection).

---

## 2. Activity Metadata (Venue, Target Dates, Host & Stakeholders)

| Field | Details |
|---|---|
| **Activity Type** | Application Deployment & Campus Student Rollout (CSE 30 Track A + Track B) |
| **Target Venue** | Saint Louis University – Main Campus (A. Bonifacio St., Baguio City) & Public Web Portal |
| **Staging Portal URL** | https://slu-egovernance-chatbot.netlify.app |
| **Source Code Repository** | https://github.com/ChazeRodriguez/slu-egovernance-chatbot-car-lexicon |
| **Target Deployment Window** | January 12, 2027 – March 20, 2027 (2nd Semester, AY 2026–2027) |
| **Hosting Infrastructure** | Netlify Edge Static Web Hosting (HTTPS/TLS, strict Content-Security-Policy headers, zero server-side PII database) |
| **Organizers & Institutional Partners** | Group 2 – AiNomally (Developers); SLU SAMCIS Department of Computer Science (Faculty Supervision); Target Campus Endorsers: University Registrar's Office (URO), Office of Student Affairs and Services (OSAS), and SLU Student Organizations (SAMCIS, SEAIT, SONAHBS) |

---

## 3. Current State of Progress

As of **December 14, 2026**, **formal campus-wide deployment and documented real-world adoption by intended SLU student users have not yet been conducted**. In strict accordance with CSE 30 submission guidelines, this document therefore reports our current technical readiness honestly without fabricated user logs or certificates, and details our concrete, scheduled deployment and validation plan for 2nd Semester AY 2026–2027.

**Verified Pre-Deployment Staging Readiness (Completed December 2026):**
- **Live Staging Prototype:** Deployed publicly on Netlify (`https://slu-egovernance-chatbot.netlify.app`) using a simplified, Chat-first single-column student interface with Light Cream Graph-Paper and Dark Neon-Glow modes, 5 flagship quick-ask prompts, and an on-demand collapsible 6-Stage NLP + ML Trace drawer.
- **Automated Quality & Security Verification:** `22/22` automated tests passing (`python3 scripts/build_all.py`), confirming exact `78/78` Python-to-browser JavaScript parity, zero `.innerHTML` DOM XSS vectors, strict CSP headers, and `0.0%` false-positive regional language detections.
- **Privacy-by-Design Architecture:** 100% client-side browser inference ensures student inquiries never leave the student's device, aligning with Republic Act No. 10173 (Data Privacy Act of 2012).

---

## 4. Phased Plan & Schedule for Official Deployment and Student Rollout

| Phase | Target Dates | Key Milestones & Deliverables | Responsible Leads |
|---|---|---|---|
| **Phase 1: Staging Freeze & Pre-Pilot Packaging** | Dec 14 – Dec 20, 2026 | Finalize simplified Chat-first web portal on Netlify, synchronize CSE 30 Research Paper & 8-minute video demo, and prepare QR poster materials + voluntary System Usability Scale (SUS) Google Form. | Chaze Rodriguez & John Andrew Angcaway |
| **Phase 2: Closed SLU Student Pilot & Native CAR Review** | Jan 12 – Jan 25, 2027 | Conduct a 2-week supervised pilot with 30–50 volunteer SLU students across SAMCIS, SEAIT, and SONAHBS (including native Ilocano, Northern Kankanaey, and Ibaloi speakers). Collect SUS scores, test screenshots, and CAR vocabulary/diacritic feedback. | Earold Delin & Keith Hernandez |
| **Phase 3: Institutional Policy Sign-Off & Model Iteration** | Feb 2 – Feb 20, 2027 | Present anonymized pilot results to SAMCIS faculty, URO, and OSAS representatives to confirm currency of all 52 SLU policies (Honors, Dropping/FDA, Shifting, Promissory Notes); refine CAR lexicon aliases and re-run leak-free 5-Fold CV. | Erick Sibayan & Chaze Rodriguez |
| **Phase 4: Public Campus Rollout & Adoption Evidence** | Mar 2 – Mar 20, 2027 | Publish approved QR flyers across SLU Main Campus student boards and recognized org pages; document verifiable usage evidence (privacy-safe aggregate Netlify visit counts, anonymized student feedback summary, and usability report). | All 5 Group 2 Members |

---

## 5. Verification Criteria & RA 10173 Safeguards

- **Adoption Evidence Targets (Post-Rollout):** At least `30+` verified SLU student pilot participants, an average System Usability Scale (SUS) score `>= 75/100`, `>= 90%` self-reported answer helpfulness on real student queries, and documented native-speaker validation sign-offs for Ilocano (`ilo`), Northern Kankanaey (`kne`), and Ibaloi (`ibl`).
- **Zero-Hallucination & Data Privacy Controls:** Every chatbot response cites an exact official SLU Student Handbook or URO section with a direct `slu.edu.ph` link, rejects non-SLU queries cleanly (`100.0%` OOD rejection), and stores zero student names, ID numbers, or raw personal queries on any external server.
