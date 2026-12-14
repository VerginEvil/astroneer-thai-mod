# ADR 0003: Automated Python + `repak` Pipeline and Hash-Preserving Locres v3 Compiler

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

คู่มือม็อดทั่วไปแนะนำให้ใช้เครื่องมือ GUI หลายตัว (FModel, UnrealLocresEditor) คลิกแยกไฟล์และนำเข้า/ส่งออกด้วยมือ ซึ่งทำซ้ำได้ยาก, ตรวจสอบข้อผิดพลาดของตัวแปรก่อนแพ็กไม่ได้, และจัดการลำบากเมื่อเกมอัปเดตแพตช์เพิ่มข้อความใหม่

จากการตรวจสอบโครงสร้างไฟล์จริงของ `ASTRONEER 1.45.1.0 Shipping`:
- `pakchunk0-WindowsNoEditor.pak` เป็น **UE4 Pak v11**, `bEncryptedIndex = 0` (ไม่เข้ารหัส), บีบอัด Zlib และ `Astro-Win64-Shipping.exe` ไม่มี Pak signature check (`PakSigningKeys = 0`, `bSignedPak = 0`)
- `Astro/Content/Localization/Game/en/Game.locres` เป็น **Locres v3** แบ่งขอบเขตส่วน Namespace/Key/Hash (`0..299,900`) ออกจาก String Array (`299,900..646,271`) อย่างชัดเจน
- `ja/Game.locres` ยืนยันว่าข้อความ non-ASCII ใช้ `FString` แบบความยาวติดลบเข้ารหัส UTF-16LE พร้อม reference count ต่อรายการ

## Decision

สร้าง **Automated CLI Build Pipeline ด้วย Python + `repak`** แทนขั้นตอน GUI แบบคลิกมือ โดยพัฒนา:
1. ตัวอ่าน Pak v11 แบบ read-only ใน Python เพื่อแตก `Game.locres` จาก Base Pak โดยตรง
2. ตัวคอมไพล์ Locres v3 แบบ **Hash Preservation** — คงส่วน header + Namespace/Key/Source hashes ต้นฉบับไว้ทุกไบต์ และเขียนใหม่เฉพาะ String Array (เข้ารหัสสตริงที่มีอักษรนอก ASCII เป็น UTF-16LE)
3. ใช้ `repak` CLI แพ็กผลลัพธ์เป็น UE 4.27 `_P.pak`

## Consequences

- **ข้อดี:** ทำซ้ำได้ 100%, รัน automated round-trip test และ QA validation ได้ก่อนแพ็ก, อัปเดตตามแพตช์เกมได้เร็วผ่าน diff sync
- **ข้อแลกเปลี่ยน:** ต้องดูแลสคริปต์ parser/compiler เอง (ลดความเสี่ยงด้วยการยึด byte-exact test กับไฟล์ `.locres` จริงของเกม)
