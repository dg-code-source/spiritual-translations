# Fresh Audit & Reorganization Report

## Overview

A full fresh audit was performed across all local files (1,375 non-`desktop.ini` files) and Google Drive exports (145 relevant `.gdoc` / `.gsheet` documents exported cleanly to Markdown/CSV). Previously generated `MASTER_ORGANIZATION_PLAN.md` assumptions were not trusted blindly; every talk folder was checked for language purity, prompt contamination, missing-source placeholders, duplicates, and privacy/secret leaks.

## Key Corrections Made

1. **Rescued 8 authentic Hindi / bilingual teachings wrongly omitted from the previous organization:**
   - `02_Ajahn_Sumedho`: *Life Is Not About the Way Things Should Be*, *Reflective Vinaya*, *Samma Samadhi*, and *What Is the Purpose and Meaning of Worldly Life*
   - `06_LP_Piak`: *How to Enter the Stream* (7,173w Hindi + 7,052w English)
   - `10_Sri_Annamalai_Swami`: *The Thoughtfree State* (1,849w bilingual)
   - `11_J_Krishnamurti`: *One Truth the Mind Cannot Accept* (3,021w Hindi + 4,575w English)
   - `12_David_Bohm`: *Representation and Presentation* (6,878w bilingual Hindi + 20,254w English)
2. **Fixed mislabeled or corrupted files inside the previous `Organized_Translations/`:**
   - `14_Life_of_Buddha/01_20_Stories_of_the_Buddha/hindi.md`: Replaced a 1,067-word prompt template with the real **44,463-word Hindi translation** exported from Google Drive.
   - `17_Life_of_Buddha/01_10_Major_Events`: Both files were prompt templates (not stories); moved to `prompts/life_of_buddha/`.
   - `01_Ajahn_Chah/09_Epilogue_and_Reference/02_Glossary_of_Pali_Words/hindi.md`: Contained the `MstrPmtLoop-v4` prompt instead of a glossary; removed, and moved the authentic English Pāli glossary to `references/Ajahn_Chah/glossary_of_pali_words.md`.
   - `02_Ajahn_Sumedho/08_Are_You_a_Slave_to_Your_Imagination/english.md`: Replaced duplicated Hindi text with the real English file from the archive.
   - `04_Ajahn_Jayasaro/01_The_Practice_of_Observation/english.md` and `07_Ram_Dass/07_Sleep_Within_Sleep_Within_Sleep/english.md`: Replaced missing-source stubs with real English sources found in the archive.
   - `08_Swami_Sharnanandji`: Renamed 5 mislabeled `english.md` files to `hindi_simple.md` / `hinglish.md` to accurately reflect their language; removed 2 missing-source stubs.
   - Removed 5 duplicate Hindi files mistakenly saved as `english.md` (*A Leaking Roof*, *Trees in the Forest*, *A Gust of Wind*, *Conversion of Sariputta and Moggallana*, *Retreat to Parileyyaka Forest*) and 3 remaining missing-source stubs (*Relaxed Attention*, *Daughters and Sons*, *The Mango Tree*).
   - Consolidated duplicated bilingual *Meditation Practice* (Ram Dass) into `bilingual.md`.
3. **Rescued valuable Google Drive-only content:**
   - `references/Swami_Sharnanandji/Mein_Ki_Khoj_OCR_merged.md` (14,903-word Devanagari OCR merged document)
   - `references/Ajahn_Sucitto/embodied_presence_and_connection.csv` (exported from `.gsheet`)
   - `prompts/gurbani/` (SGGS Source Locator + Gurbani phonetic Devanagari prompts)
   - `prompts/book_reading/` (*Parami* study assistant prompts + prompt checker)
   - `prompts/youtube/` (filler removal & punctuation prompts)
   - `prompts/other_traditions/kabir_poem_translation_project.md`
   - `translations_pending/Ajahn_Chah/A_Tree_in_a_Forest/` (untranslated English stories + OCR book text)
   - `translations_pending/Atmananda_Krishna_Menon/direct_path_2000_word_essay.md`
4. **Standardized formatting & numbering:**
   - Renumbered verified collections sequentially (`01`–`15`, removing previous gaps `05`, `06`, `11`–`14`).
   - Stripped stray UTF-8 BOMs and normalized line endings to LF.

## Items Intentionally Excluded from Git

All original files not submitted to Git were preserved outside the repository in a separate non-Git archive folder (nothing was deleted):
- Large audio/video/image media (`Archive/` ~174 GB, loose `.mp4`/`.png` files)
- Unrelated non-spiritual / scratch folders (e.g., unrelated OCR conversion folders and per-page scratch images/docs)
- Redundant prompt backups/older iterations (`backup/`, `Version2/`, `Version3/`, `expriment-1/`, `expriment-2/`, older `v1`–`v4` recipe copies)
- Duplicate PDF scans and Word temp lock files (`~$alysis.docx`)
- Empty Google Doc stub (root `Prompt Checker.gdoc`, 0 words)
- Published third-party book DOCX (`Parami-Ways-to-Cross-Lifes-Floods-Ajahn-Sucitto.docx`) kept out of the public repository
- Google Drive shortcut stubs (`.gdoc`, `.gsheet`) and Windows `desktop.ini` files
