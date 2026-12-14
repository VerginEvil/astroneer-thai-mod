# ADR 0005: Namespace JSON Catalog, QA Gate, Patch Diff Sync & AML Packaging

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

`Game.locres` มีขนาด 6,450 คีย์ (~41,287 คำ, 95 Namespaces) ซึ่งใหญ่เกินกว่าจะแปลรวดเดียวหรือแก้ในไฟล์เดียวโดยไม่เกิดความขัดแย้ง อีกทั้งข้อความในเกมมีตัวแปร `{0}`, `{itemName}`, `<exo_request_module>`, `<UNSET>` และข้อความหลายบรรทัด 321 รายการ ซึ่งหากแปลผิดรูปแบบอาจทำให้เกมแสดงผลเพี้ยนหรือ crash

นอกจากนี้ใน Base Pak ยังมี `Engine.locres` (~1.6 MB) และ `OnlineSubsystem*.locres` ซึ่งส่วนใหญ่เป็นข้อความระดับเอนจิน

## Decision

1. **Namespace Translation Catalog:** จัดเก็บงานแปลเป็นไฟล์ JSON แยกตาม 95 Namespaces (`key`, `source`, `target`, `status`) เพื่อให้อ่าน Git diff ง่ายและรองรับการแปลทีละหมวด พร้อมคำสั่งแปลงเป็น/จาก **CSV UTF-8 BOM** สำหรับตรวจแก้ใน Excel / Google Sheets
2. **Pre-build QA Gate:** บังคับตรวจความครบถ้วนของ placeholders/tags และโครงสร้าง `\n` เป็น Hard Error ก่อนคอมไพล์ `.locres` และแจ้ง Warning เมื่อข้อความ UI สั้นยาวเกินสัดส่วนที่กำหนด
3. **Non-Destructive Patch Diff Sync:** เมื่อแตกไฟล์จากเกมเวอร์ชันใหม่ให้ diff เทียบกับ catalog เดิมเพื่อเก็บคำแปลที่เสร็จแล้วไว้ครบ 100% และทำเครื่องหมายเฉพาะคีย์ที่เพิ่มหรือเปลี่ยนข้อความต้นฉบับ
4. **AstroModLoader Packaging & Secondary Locres Scope:** แพ็กตามมาตรฐาน `000-AstroneerThai-<version>_P.pak` พร้อม `metadata.json` และจำกัดขอบเขต v1 ไว้ที่ `Game.locres` เป็นหลัก โดยแก้ `Engine.locres` เฉพาะข้อความที่พบหลุดจริงระหว่างทดสอบเล่นเกม

## Consequences

- **ข้อดี:** แบ่งแปลเป็น 3 เฟสได้เป็นระบบ, คุมคำศัพท์ด้วย `docs/glossary.md` ได้แม่นยำ, รองรับผู้เล่นทั้งแบบลงม็อดเองและ AstroModLoader, ไม่เสียเวลาแปลข้อความเอนจินที่ผู้เล่นไม่เคยเห็น
- **ข้อแลกเปลี่ยน:** ต้องรันขั้นตอน sync + build ผ่าน CLI แต่ทั้งหมดเป็นอัตโนมัติในคำสั่งเดียว
