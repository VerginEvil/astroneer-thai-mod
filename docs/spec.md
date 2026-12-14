# ASTRONEER Thai Localization Mod & Automated Build Pipeline

- **Status:** `ready-for-agent`
- **Target Build:** `ASTRONEER 1.45.1.0 Shipping`

## Problem Statement

ผู้เล่นชาวไทยของเกม ASTRONEER (แนวสำรวจอวกาศ ขุดทรัพยากร แซนด์บ็อกซ์เอาชีวิตรอด สร้างฐานและยานพาหนะ) ไม่สามารถเล่นเกมเป็นภาษาไทยได้ เนื่องจากตัวเกมเวอร์ชัน `1.45.1.0 Shipping` รองรับเพียง 14 ภาษา (ไม่มีภาษาไทย) และฟอนต์หลักของเกมทั้งหมดมีอักษรไทยเพียง 0–1 ตัว ทำให้หากใส่ข้อความภาษาไทยเข้าไปจะแสดงเป็นช่องสี่เหลี่ยม (`□□□`) อีกทั้งขั้นตอนการทำม็อดแบบดั้งเดิมที่ต้องคลิกมือผ่านหลายโปรแกรม (FModel, UnrealLocresEditor) และต้องติดตั้ง Unreal Engine 4.27.2 ขนาดหลายสิบ GB เพื่อ Cook ฟอนต์นั้นยุ่งยาก ทำซ้ำได้ยาก และดูแลต่อไม่ได้เมื่อเกมออกแพตช์อัปเดตเพิ่มข้อความใหม่

## Solution

สร้างม็อดแปลภาษาไทยสำหรับ ASTRONEER พร้อม **Automated CLI Build Pipeline** ในโปรเจกต์แยกนอกโฟลเดอร์ Steam ที่สามารถแตกข้อความต้นฉบับ, จัดการงานแปลแบบแยกหมวดหมู่พร้อมพจนานุกรมคำศัพท์กลาง (Glossary), ตรวจสอบตัวแปรและข้อผิดพลาดอัตโนมัติ (QA Gate), คอมไพล์ไฟล์ `Game.locres` v3 แบบคง Hash เดิม 100%, แทนที่ไฟล์ Runtime Font Face (`.ufont`) 3 น้ำหนัก (Light/Regular/Bold) และฟอนต์สำรองด้วยฟอนต์ไทย-อังกฤษ Open Source (Prompt / Kanit) โดยไม่ต้องติดตั้ง Unreal Engine 4.27.2 และแพ็กเป็นไฟล์ Patch Pak (`_P.pak`) ที่รองรับทั้งการติดตั้งแบบวางไฟล์เองและ AstroModLoader

## User Stories

1. As a Thai ASTRONEER player, I want to drop a single `_P.pak` mod file into the game's Paks directory and launch ASTRONEER immediately in Thai without configuring Steam launch options, so that installing the mod is effortless.
2. As a Thai ASTRONEER player, I want to install and manage the mod through AstroModLoader using standard naming and embedded metadata, so that it works cleanly alongside my other mods.
3. As a Thai ASTRONEER player, I want to read the main menu, settings, pause menu, and co-op screens in clear natural Thai, so that I can configure and start games comfortably.
4. As a Thai ASTRONEER player, I want to read all resource names, items, modules, buildings, vehicles, and planet names in consistent sci-fi Thai terminology, so that I never get confused between crafting recipes, tooltips, and missions.
5. As a Thai ASTRONEER player, I want to read missions, data logs, tutorials, rail/snail quests, and expansion content in fluent Thai, so that I can follow the game's progression and lore without needing a translator.
6. As a Thai ASTRONEER player, I want Thai vowels and tone marks (such as `น้ำ`, `ที่ตั้ง`, `พื้นที่`) to render cleanly without floating, colliding, or turning into `□□□` across 2D menus and 3D in-world control panels, so that the game looks native and readable.
7. As a Thai ASTRONEER player, I want Light, Regular, and Bold visual hierarchy preserved in Thai typography across headers, buttons, and body descriptions, so that the UI retains ASTRONEER's clean aesthetic.
8. As a Thai ASTRONEER player, I want long Thai descriptions on mission boards and tooltips to wrap naturally at Thai word boundaries without clipping off-screen, so that instructions remain legible.
9. As a Thai ASTRONEER player, I want standard game controller/keyboard icons and international abbreviations (`RTG`, `QT-RTG`, `VTOL`, `EXO`, `U/s`) to remain intact, so that gameplay cues and power readouts stay unambiguous.
10. As a Thai ASTRONEER player, I want to remove the mod cleanly and revert the game to unmodified English without verifying or reinstalling Steam files, so that trying the mod carries zero risk.
11. As a mod maintainer, I want all source scripts, translations, fonts, and documentation isolated in a dedicated project repository outside the Steam installation directory, so that Steam updates or file verification never wipe my work.
12. As a mod maintainer, I want a single-command extraction step that reads the unencrypted Base Pak (Pak v11) archive directly and splits all 6,450 keys into a Namespace Translation Catalog, so that I never rely on manual GUI extraction.
13. As a mod maintainer, I want the Namespace Translation Catalog to track `source`, `target`, and review `status` per key in clean diffable text files, so that I can translate incrementally in 3 phases (PoC → Core → Complete) under Git version control.
14. As a mod maintainer, I want an AI-assisted batch translation workflow anchored to a central Game Glossary, so that terminology stays identical across all 95 namespaces and 41,000+ words.
15. As a mod maintainer, I want to export any or all namespaces to spreadsheet-friendly CSV and import human edits back into the catalog, so that reviewers can polish translations in Excel or Google Sheets.
16. As a mod maintainer, I want an automated QA Gate that blocks builds whenever placeholders (`{0}`, `{itemName}`), markup tags (`<...>`), or newline structures deviate from the English source, so that broken strings can never crash or corrupt the game.
17. As a mod maintainer, I want the QA Gate to flag Thai translations that significantly exceed English string length on short UI labels, so that I can shorten copy before it overflows buttons or 3D panels.
18. As a mod maintainer, I want the Locres v3 compiler to preserve every original Namespace hash, Key hash, and Source string hash byte-for-byte while encoding Thai strings in UTF-16LE, so that Unreal Engine resolves every key reliably without needing closed-source GUI editors.
19. As a mod maintainer, I want to swap the Thai font family (e.g., `Prompt`, `Kanit`, `Chakra Petch`) through a single configuration value and rebuild immediately, so that I can compare typography in-game without re-cooking Unreal Engine assets.
20. As a mod maintainer, I want a single build command that validates translations, compiles `Game.locres`, bundles the configured 3-weight Thai Runtime Font Face payloads and fallback font, attaches AstroModLoader Metadata, and packs a valid UE 4.27 Patch Pak, so that releases are 100% reproducible.
21. As a mod maintainer, I want one-command deploy and uninstall/clean actions targeting the game's Paks directory, so that testing iterations in-game take seconds.
22. As a mod maintainer, I want a non-destructive Patch Diff Sync extraction mode that merges newly added or modified keys from future ASTRONEER game updates into my existing translation catalog without erasing completed Thai translations, so that keeping the mod up to date after game patches is fast.
23. As a mod maintainer, I want the build configuration to keep the Culture Target parameterized (defaulting to `en` overwrite in v1), so that adding a standalone `th` culture with in-game menu switching remains straightforward in a future release.
24. As a contributor or future maintainer, I want Architecture Decision Records (ADRs) and a Domain & Game Glossary maintained alongside the project, so that every technical choice and terminology rule is documented and traceable.

## Implementation Decisions

- **Project Isolation & Governance:** Maintain the entire mod toolchain, Namespace Translation Catalog, font assets, and governance documents (ADRs, Domain & Game Glossary, and test plan) inside a standalone Git repository separate from the Steam game directory. Treat the game installation strictly as read-only input during extraction and touch only the managed Patch Pak during deployment and cleanup.
- **Culture Target Activation (v1):** Target the English localization culture (`en`) inside the Patch Pak so Thai activates automatically with zero Steam Launch Options. Parameterize the Culture Target in build configuration so a future release can switch to a dedicated `th` culture with updated localization metadata and in-game language menu patching without rewriting the pipeline.
- **Direct Base Pak Extraction:** Implement a read-only Pak v11 reader module that parses the unencrypted Base Pak index and extracts localization binaries (and inspects reference font and metadata entries) directly without requiring external GUI unpackers.
- **Hash-Preserving Locres v3 Compiler:** Implement a bidirectional Locres v3 codec module that reads the base binary structure and recompiles translated binaries via Hash Preservation — keeping every original Namespace hash, Key hash, and Source hash verbatim while rebuilding only the deduplicated String Array (encoding non-ASCII entries as negative-length UTF-16LE strings with exact reference counts, matching the shipped Japanese Locres format).
- **Direct Runtime Font Face Replacement (No UE 4.27 Editor Required):** Replace the four raw TrueType Runtime Font Face payloads referenced by ASTRONEER's Composite Font (`NDAstroneer-Light_V2`, `NDAstroneer-Regular_V2`, `NDAstroneer-Bold_V2`, and `DroidSansFallback`) directly with OFL-licensed Thai+Latin TTF fonts (defaulting to `Prompt`, with `Kanit` and other OFL families selectable via configuration). Because the base fonts contain zero Private Use Area game icons and the game binary ships with HarfBuzz FullShaping and the ICU Break Iterator (`thaidict.dict`), no asset cooking is required. Vertical font metric calibration can be layered as an optional build-time transform if live UI testing reveals clipping.
- **Namespace Translation Catalog & CSV Bridge:** Store translation records as structured JSON partitioned by Localization Namespace, capturing key, source, target, and review status (`todo`, `draft`, `reviewed`). Provide a lossless UTF-8 BOM CSV export and import interface for spreadsheet-based review.
- **Automated QA Gate:** Enforce pre-build validation rules covering: exact preservation of curly-brace placeholders and angle-bracket tags (hard error), newline structure integrity (hard error), missing or unexpected key detection (hard error), and length-ratio overflow advisories for short UI strings (warning).
- **Non-Destructive Patch Diff Sync:** When re-extracting after an ASTRONEER update, diff incoming English source strings against the existing catalog: preserve untouched translations, append new keys as `todo`, mark keys whose English source changed for re-review, and flag removed keys without silently discarding completed work.
- **Mod Packaging & Deployment:** Package the staged mod tree into a UE 4.27 Patch Pak (`_P.pak`) archive using `repak`, following the AstroModLoader naming convention (`000-AstroneerThai-<version>_P.pak`) with embedded AstroModLoader Metadata. Provide CLI deploy and clean commands that copy or remove only the managed Patch Pak.
- **Terminology Policy:** Standardize sci-fi exploration, resource-gathering, survival, and base/vehicle-building terminology in the central Glossary — transliterate planet names and specialized minerals into Thai, translate equipment, buildings, and vehicles functionally without English parenthetical suffixes (to avoid 3D panel overflow), and preserve universal abbreviations (`RTG`, `QT-RTG`, `VTOL`, `EXO`, `U/s`).
- **Secondary Localization Scope:** Scope v1 strictly to the primary `Game.locres` catalog (6,450 keys). Audit secondary engine and online-subsystem localization archives only if live playthrough testing reveals visible untranslated English strings.

## Testing Decisions

- **What makes a good test:** Tests verify externally observable outputs and invariants at module and pipeline boundaries (compiled binary validity, round-trip fidelity, QA error detection, and packaged archive contents) rather than asserting on private helper calls or internal implementation details.
- **Automated Build Pipeline Seam (Primary Automated Seam):**
  - End-to-end tests executing extraction, QA validation, Locres v3 compilation, font bundling, and Pak v11 packaging against fixture and real game inputs, then parsing the generated `_P.pak` and `Game.locres` back out to confirm byte-accurate Hash Preservation, exact Thai UTF-16LE string round-trip, complete Thai glyph and OpenType (`GPOS`/`GSUB`) table presence in bundled Runtime Font Faces, and zero corrupted placeholders.
  - Boundary tests feeding intentionally broken placeholders, missing tags, corrupted newlines, CSV round-trip edits, and simulated game-update key diffs through the QA Gate and Patch Diff Sync commands to verify errors block builds and existing translations survive updates.
- **Game Runtime Visual Seam (Manual In-Game QA Seam):**
  - Structured visual checklist executed inside the live Steam build at each phase milestone (PoC, Phase 2A, Phase 2B, Phase 3A, Release v1.0.0) inspecting Main Menu, Settings, Backpack, Printer/Trade/Condenser 3D Control Panels, Mission Board, and DataLog for glyph completeness, HarfBuzz vowel/tone-mark placement, ICU Thai line wrapping, UI truncation, and clean uninstall revert.
- **Prior art:** Greenfield project — this establishes the repository's initial automated test harness and visual verification protocol.

## Out of Scope

- Installing or using Unreal Engine 4.27.2 Editor to cook custom `.uasset` or `.uexp` assets or rebuild legacy unused `ASTROFONT` DistanceField bitmap atlases.
- Adding a separate `th` culture entry to the in-game Language dropdown via binary patching or Steam Launch Option `-culture="th"` workflows in v1 (deferred to v2 if desired).
- Translating pre-rendered video files, baked image textures containing English art text, or audio/voice lines.
- Full translation of engine or online-subsystem localization archives unless specific user-visible leaks are discovered during v1.0.0 playthrough QA.
- Automatic cloud translation API integrations or web-based crowdsourcing platforms.

## Further Notes

- **Observed Engine Baseline (`ASTRONEER 1.45.1.0 Shipping`):**
  - Base Pak (`pakchunk0-WindowsNoEditor.pak`): UE4 Pak v11, unencrypted (`bEncryptedIndex = 0`), Zlib-compressed, 46,327 entries, no IoStore (`.utoc`/`.ucas`).
  - Primary localization (`Game.locres`): Locres v3, 6,450 keys across 95 namespaces, 6,020 unique strings (~41,287 words), 0 plural/gender ICU tags, 2 angle-bracket tokens, 321 multiline strings.
  - Runtime fonts: `NDAstroneer-Light_V2`, `NDAstroneer-Regular_V2`, `NDAstroneer-Bold_V2`, and `DroidSansFallback` are raw TTF `.ufont` payloads with `PUA = 0` (no hidden game icons) and 0–1 Thai glyphs (`U+0E01..U+0E5B`). Legacy `ASTROFONT` / `AstroFont_Bold` have 0 active references across scanned UI assets.
  - Executable (`Astro-Win64-Shipping.exe`, REA `inspect_pe_resources` Evidence `ev_bac0210e8ae50586cdeec1e514e8ef4ab67393b7c4b0be76b93064c25cb23329`): contains HarfBuzz (`hb_shape`, `FullShaping`) and no Pak signature enforcement (`PakSigningKeys = 0`, `bSignedPak = 0`); ICU Thai break-iterator dictionary (`thaidict.dict`) is present in Base Pak.
- **External Dependencies:** Open-source `repak` CLI and Google Fonts OFL Thai font files (`Prompt`, optionally `Kanit` / `Chakra Petch`).
