# Audit & Remediation Report

## Summary

Following the initial repository import (`15c2178`), a full **10-step forensic review**, a **100-check automated audit**, and a **lecture-by-lecture review of every Ajahn Chah work** were executed. Every confirmed error, wrong mapping, duplicate, AI-chat leak, encrypted PDF, and Google Docs formatting artifact has been remediated.

## Key Fixes Applied

### Ajahn Chah (`01_Ajahn_Chah`)
- **Moved 2 wrongly mapped talks to `translations_pending/`** (previous `hindi.md` files were duplicates of other talks): `Learning to Listen` (was *Listening Beyond Words*) and `Questions and Answers with Ajahn Chah` (was *Bodhinyana Q&A*).
- **Restored `02_A_Taste_of_Freedom/03_The_Path_in_Harmony`** with its complete Hindi translation exported from `समाधि और ज्ञान का मार्ग.gdoc` (`2,301w`, `6,785` Devanagari chars).
- **Marked `03_Living_Dhamma/09_Toward_the_Unconditioned` as `status: "partial"`**: anchor alignment confirmed opening and closing match, while the back half (~40–95%) is compressed/missing (`superstition/fads` at EN 72% absent).
- **Deduplicated `09_A_Tree_in_a_Forest/01_The_Pierced_Football`** into a single clean `bilingual.md` and stripped the appended video storyboard table.
- **Added 4 omitted EN+HI similes** to `10_Dhamma_Similes/` (*Damming Wild Water*, *Dirty vs. Clean Clothes*, *Colored Rain Water*, *Training Animals*) and `पढ़ाई और अभ्यास: सच्ची सीख` to `11_Short_Stories/`.
- **Replaced encrypted `A_Tree_in_a_Forest.pdf`** with the unlocked 118-page edition (`encrypted=False`), added clean OCR for pp. 17–42 (`pages_17_42_clean_ocr.md`), stripped storyboards and fixed `apple_orchard.md` filename typo.
- Stripped `docs.google.com` source banners (`53` files), stray `________________` dividers (`12` files), and social hashtags (`A_Leaking_Roof`).
- Renumbered top-level folders sequentially (`01`–`11`) and added [`translations/01_Ajahn_Chah/COMPLETENESS.md`](../translations/01_Ajahn_Chah/COMPLETENESS.md).

### Other Collections, Prompts & References
- **`02_Ajahn_Sumedho`:** Removed duplicate talk *Life Is Not About the Way Things Should Be*, added missing YAML frontmatter to *Are You a Slave to Your Imagination* `english.md`, and renumbered subfolders sequentially (`01`–`11`).
- **`07_Ram_Dass`:** Upgraded *Seasons of Our Lives* (`Hindi-text.md`, `20,160` Deva) and *Who Am I* (with introduction, `19,969` Deva); switched *Becoming Ram Dass* (`v5.txt`, removing `306` `<br>` tags) and *No Such Thing As Mundane* (`fourth.txt`, removing AI `REFINEMENT SUMMARY` header) to clean Hindi-only editions; stripped `1,850` raw YouTube timestamps from *No Such Thing As Mundane* `english.md`; labeled *Beyond Success* as `summary`.
- **`08_Swami_Sharnanandji`:** Removed `SESSION STATE` chat leaks and `218` `<br>` tags from *अपनी प्रसन्नता* and *सूक्ष्म ज्ञान*; stripped `241` raw timestamps from *करो सेवा*; switched *मैं क्या है* `hindi_simple.md` to clean prose (`v3.txt`, removing AI preamble); added omitted *अपनी प्रसन्नता* glossary to `prompts/swami_sharnanandji/`. *(Note: `Mein_Ki_Khoj_new.pdf` 50-page copy remains preserved in the non-Git archive.)*
- **`12_David_Bohm`:** Labeled `01` (`condensed`) and `02` (`summary`) accurately.
- **`14_Life_of_Buddha`:** Unescaped `819` Google Docs backslash escapes in *20 Stories* `english.md` so all headings render cleanly.
- **`15_Canonical_Events`:** Removed Events 1 & 2 (verbatim duplicates of Events 1 & 2 inside *20 Stories of the Buddha* `hindi.md`); kept unique *The Mango Tree* as `01`.
- **`prompts/` & `references/`:** Removed duplicate `recipe_template.txt`; added `training_project_sample.json`; fixed filename typos (`Consolidated output`, `Linguistic-check.md`); closed unmatched code fence in `Translation-Prompt-v1.md`; unescaped `31` prompt files and `Mein_Ki_Khoj_OCR_merged.md`; stripped UTF-8 BOM from `word-list.csv`; normalized CRLF→LF across CSV/HTML files.

## Excluded From Git (Preserved Outside Repo)

- Large audio/video/image media (`~174 GB`), unrelated non-spiritual/OCR scratch folders, redundant prompt backups/old versions, duplicate PDF scans, empty stubs, and published third-party book DOCX (*Parami*).
- Misplaced *Swami Sharnanandji* 5-column QA table (`चित्त शुद्धि जीवन का सार.gdoc`) found inside the original Ajahn Chah folder.
