# Group 2 – AiNomally | CSE 30 8-Minute Video Presentation Script (10 Slides, 1:20 Per Speaker)

**Course:** CSE 30 – CS Special Topics (Natural Language Processing)  
**Institution:** Saint Louis University (SAMCIS – Department of Computer Science), Baguio City  
**Instructor:** Prof. Dalos D. Miguel  
**Deck Format:** 10-Slide Canva `EAG-QJ6Vos4` Graph-Paper Edition (Strict <= 8:00 Ceiling; 5 Speakers × 1:20 Each = 6:40 Spoken + Transitions/Brief Demo Clip)
**Total Spoken Word Count:** 985 words (~7.3 minutes spoken at 135 wpm — strictly inside 8:00 limit)

| Speaker | Slides Covered | Timestamp Window | Target Duration |
|---|---|---|---|
| **Chaze Ezkys M. Rodriguez** | Slides 1–2 | `0:00 – 1:20` | `1:20` |
| **Keith Russel Hernandez** | Slides 3–4 | `1:20 – 2:40` | `1:20` |
| **Earold Jan Delin** | Slides 5–6 | `2:40 – 4:00` | `1:20` |
| **Erick James Sibayan** | Slides 7–8 | `4:00 – 5:20` | `1:20` |
| **John Andrew Angcaway** | Slides 9–10 | `5:20 – 6:40` (+ optional 30–40s live app clip) | `1:20` |

---

## Slide 1

[Speaker 1: Chaze Rodriguez | 0:00–0:35 (0:35) | Total Slot: 1:20]
Good day, Professor Dalos Miguel and fellow Louisians! We are Group 2, AiNomally—John Andrew Angcaway, Earold Jan Delin, Keith Russel Hernandez, Erick James Sibayan, and I am Chaze Ezkys Rodriguez. Today we present our CSE 30 NLP Term Project: the SLU eGovernance Multilingual Chatbot and Cordillera Administrative Region Electronic Lexicon. In under eight minutes, we will show how we unified 52 verified Saint Louis University policies, 176 CAR lexicon entries, and a 95.43% 5-fold Linear SVM into a fast, simplified student assistant.

## Slide 2

[Speaker 1: Chaze Rodriguez | 0:35–1:20 (0:45) | Total Slot: 1:20]
Slide 2 frames why this matters in Baguio City. First, urgent student questions—like Latin honors GWA cutoffs, when absences become permanent FDA, or shifting between SAMCIS and SEAIT—are scattered across handbooks and URO notices, pushing students to ask in Taglish on #SLUFreedomWall. Second, standard English NLP breaks on Ilocano, Kankanaey, and Ibaloi affixes and ignores cultural roots like inayan and tongtong. Our project addresses both CSE 30 tracks: Track A delivers a 176-entry CAR electronic lexicon, and Track B delivers a hardened hybrid chatbot across 10 SLU domains. Over to Keith Hernandez for our architecture and scaling.

## Slide 3

[Speaker 2: Keith Hernandez | 1:20–2:00 (0:40) | Total Slot: 1:20]
Thank you, Chaze. Slide 3 shows our reproducible 5-stage pipeline runnable with one command: python3 scripts/build_all.py, using zero external ML dependencies. Stage 1 unifies #SLUFreedomWall inquiries with 52 verified SLU Handbook and URO rules. Stage 2 runs acronym-safe cleaning, protecting SAMCIS, TOR, and CAR hyphens while fixing edge cases like medical 'ill' and possessive 's. Stage 3 runs guarded bilingual morphology; Stage 4 trains our Linear SVM hybrid ranker; and Stage 5 builds our simplified client-side portal. Before scaling, we also audited and fixed five Midterm discrepancies, locked in by 22 automated tests.

## Slide 4

[Speaker 2: Keith Hernandez | 2:00–2:40 (0:40) | Total Slot: 1:20]
Slide 4 shows our verified Midterm-to-Finals growth. Our balanced corpus scaled 14.6 times from 24 to 350 documents—exactly 35 per intent across all 10 operational domains, spanning 151 English, 109 Taglish, and 90 Cordilleran code-switched utterances. Authoritative SLU policies grew 4.3 times from 12 to 52, explicitly covering high-demand rules like Latin Honors, Voluntary Dropping versus Permanent FDA, Promissory Notes, and Petition Classes. Finally, our lexicon reached 176 entries and our unseen test set reached 75 leak-free queries. Passing to Earold Delin for Track A.

## Slide 5

[Speaker 3: Earold Delin | 2:40–3:20 (0:40) | Total Slot: 1:20]
Thank you, Keith. Slide 5 covers Track A: our 176-entry SLU and CAR Electronic Lexicon, comprising 52 Ilocano, 42 Northern Kankanaey, 48 SLU/Taglish, and 34 Ibaloi entries grounded in Constantino, Rubino, Vanoverbergh, and Ballard. Our guarded morphological analyzer in car_morphology.py blocks naive English over-stemming—so management and magnify stay intact—while normalizing Philippine and Cordilleran inflections like agadal to adal, man-obla to obla, and honors to honor. Crucially, separating Native_Aliases from English Semantic_Aliases guarantees zero false-positive regional language greetings.

## Slide 6

[Speaker 3: Earold Delin | 3:20–4:00 (0:40) | Total Slot: 1:20]
Slide 6 highlights five rows from our machine-readable CSV schema alongside our verified Midterm Bag of Words baseline. Each lexicon row captures ISO 639-3 tags, roots, affixes, English and Filipino glosses, and intent mappings—from SLU acronyms like samcis to Ilocano agadal, Kankanaey inayan, Ibaloi tongtong mediation, and karim for academic honors and promissory pledges. On the right, our audited Midterm baseline stands at 624 filtered tokens, 426 unique stems, semester synced at 8 occurrences, and 19 verified recurring bigrams. Handing it to Erick Sibayan for supervised ML benchmarks.

## Slide 7

[Speaker 4: Erick Sibayan | 4:00–4:40 (0:40) | Total Slot: 1:20]
Thank you, Earold. Slide 7 presents our pure-Python Supervised Intent Classification benchmarks under leak-free Stratified 5-Fold Cross-Validation across all 350 balanced documents. To prevent validation leakage, sublinear TF-IDF unigram and bigram vocabularies are refit strictly inside each training fold. One-vs-Rest Linear SVM led the benchmark at 95.43% accuracy and 95.43% Macro F1—334 exact hits out of 350, scoring a perfect 35 out of 35 on both Shifting and Facilities & Labs—closely followed by Multinomial Naive Bayes and L2 Logistic Regression tied at 94.89% Macro F1.

## Slide 8

[Speaker 4: Erick Sibayan | 4:40–5:20 (0:40) | Total Slot: 1:20]
Slide 8 shows how our hybrid ranker fuses sublinear TF-IDF cosine, lexicon boosting, softmax-calibrated SVM intent probabilities, and niche Handbook anchors—validated across 75 strictly unseen queries with zero training overlap. Raw TF-IDF starts at 84.1% Top-1 with 0% out-of-domain safety. Cleaning and CAR morphology lift Top-1 to 87.0%; adding the lexicon and OOD gate pushes OOD rejection immediately to 100.0%; and Full Hybrid Stage D jumps to 98.6% Top-1 (68/69), 100.0% Top-3 recall, 0.9928 MRR, and 0.0% false-positive CAR detection. Over to John Andrew for live demos and rollout!

## Slide 9

[Speaker 5: John Andrew Angcaway | 5:20–6:00 (0:40) | Total Slot: 1:20]
Thank you, Erick. Slide 9 showcases our flagship niche Handbook queries and simplified Chat-first web portal. Asking for Latin honors returns exact Policy 133 cutoffs: 93%+ Summa (no grade below 85%), 91–92.99% Magna (<80%), and 88–90.99% Cum Laude (<78%) with zero failures or drops. Asking 'dropped versus permanently dropped' triggers Comparative Synthesis on Policy 134: voluntary WP/DRP before finals versus permanent 20% FDA (11th MWF or 8th TTh absence) plus the 3-consecutive-absence OSAS Readmission Slip. The simplified portal hides the 6-stage NLP trace behind one toggle, enforces zero .innerHTML XSS defense, and passes 78/78 Python-to-JS parity checks.

## Slide 10

[Speaker 5: John Andrew Angcaway | 6:00–6:40 (0:40) | Total Slot: 1:20]
To close on Slide 10: every number across our paper, code, and simplified portal is 100% reproducible—350 balanced docs, 52 SLU policies, 176 CAR lexicon entries, 95.43% 5-fold SVM F1, 98.6% unseen Top-1 accuracy, and 22 passing automated tests running privately client-side under RA 10173. Our live staging prototype is hosted on Netlify, with formal SLU student pilot testing scheduled for January 2027, URO/OSAS review in February, and full campus launch in March 2027. Agyamanak! Iyaman! Thank you for listening!
