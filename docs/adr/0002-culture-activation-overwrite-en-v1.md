# ADR 0002: Culture Activation Strategy (Overwrite `en` in v1)

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

จากการตรวจสอบ `pakchunk0-WindowsNoEditor.pak` (`ASTRONEER 1.45.1.0 Shipping`) พบว่า:
- `Astro/Content/Localization/Game/Game.locmeta` ระบุรายการ compiled cultures ไว้ 14 ภาษา (ไม่มี `th`)
- `Astro/Content/Globals/LocalizationCultureOptions.uasset/.uexp` เก็บ map ของรายการภาษาที่แสดงในเมนูตั้งค่าเกม (14 ภาษา)

การเพิ่มภาษาไทยให้สลับได้ในเกมหรือผ่าน Steam มี 3 ทางเลือก:
1. ทับภาษาอังกฤษ (`Astro/Content/Localization/Game/en/Game.locres`)
2. เพิ่มโฟลเดอร์ `th/` + แก้ `Game.locmeta` + แก้ไบนารี `LocalizationCultureOptions.uexp`
3. เพิ่มโฟลเดอร์ `th/` + แก้ `Game.locmeta` + บังคับผู้เล่นใส่ `-culture="th"` ใน Steam Launch Options

## Decision

เลือกแนวทาง **(1) ทับ `en/Game.locres`** เป็นค่าเริ่มต้นสำหรับ `v1.0.0` เพื่อให้ผู้เล่นเพียงวางไฟล์ `_P.pak` ก็เล่นเป็นภาษาไทยได้ทันทีโดยไม่ต้องตั้งค่า Steam หรือเสี่ยงแก้ไข `.uexp` ของเมนูเลือกภาษาที่จะเปราะบางเวลาเกมอัปเดต ทั้งนี้ให้ **parameterize ค่า Culture Target ใน build configuration** ไว้ล่วงหน้า

## Consequences

- **ข้อดี:** ประสบการณ์ติดตั้งง่ายที่สุดสำหรับผู้เล่นทั่วไป (`drop-and-play`), ไม่มีความเสี่ยงจากการแก้ asset `.uexp` ของระบบ UI
- **ข้อแลกเปลี่ยน:** ใน v1 ผู้เล่นไม่สามารถสลับกลับเป็นภาษาอังกฤษจากเมนูในเกมได้ (ต้องใช้คำสั่ง `clean` หรือย้ายไฟล์ `_P.pak` ออก) แต่สามารถต่อยอดเป็นโหมด `th` แยกภาษาได้ใน v2 โดยไม่ต้องรื้อ pipeline
