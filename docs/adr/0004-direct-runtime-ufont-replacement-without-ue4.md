# ADR 0004: Direct Runtime `.ufont` Replacement Without Unreal Engine 4.27.2

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

ปกติการทำม็อดฟอนต์ Unreal Engine 4 มักต้องติดตั้ง Unreal Engine 4.27.2 Editor (ขนาดหลายสิบ GB) เพื่อ import ฟอนต์และ Cook เป็น `.uasset`/`.uexp`/`.ufont`

แต่จากการวิเคราะห์ไฟล์จริงใน `pakchunk0-WindowsNoEditor.pak` และ `Astro-Win64-Shipping.exe` พบข้อเท็จจริงดังนี้:
1. จากการสแกน UI `.uasset` 2,407 ไฟล์ + แผงควบคุม 3D: UI หลักเกือบทั้งหมดชี้ผ่าน `AstroneerFont`, `NDAstroneer-Bold_0_Font` และ `NDAstroneer-Regular_Font` ไปยัง **Runtime Font Face (`.ufont`) เพียง 4 ไฟล์** คือ `NDAstroneer-Regular_V2.ufont`, `NDAstroneer-Bold_V2.ufont`, `NDAstroneer-Light_V2.ufont` และ `DroidSansFallback.ufont` (ส่วน `ASTROFONT` / `AstroFont_Bold` แบบ bitmap distance-field มี 0 refs ใน UI ปัจจุบัน)
2. ไฟล์ `.uexp` ของ `UFontFace` เหล่านี้มีขนาด ~112 ไบต์ อ้างเฉพาะ relative path ไปยัง `.ufont` โดยไม่มี checksum หรือขนาดไฟล์กำกับ
3. ไฟล์ `.ufont` ทั้ง 4 ไฟล์เป็น **TrueType (`.ttf`) ดิบๆ** และมี `PUA = 0` (ไม่มีไอคอนเกมซ่อนอยู่ใน Private Use Area) แต่มีอักษรไทยเพียง 0–1/91 ตัว
4. `Astro-Win64-Shipping.exe` มี **HarfBuzz** (`hb_shape`, `FullShaping`) และ Base Pak มี **ICU Thai Break Iterator** (`thaidict.dict` + `th.res`) ครบในตัว

## Decision

**ไม่ติดตั้ง Unreal Engine 4.27.2** และใช้วิธี **แทนที่ไฟล์ `.ufont` ทั้ง 4 ไฟล์ใน Patch Pak โดยตรง** ด้วยฟอนต์ไทย+อังกฤษ Open Source (ลิขสิทธิ์ OFL) ที่มีตาราง OpenType `GPOS`/`GSUB` โดยตั้งค่าเริ่มต้นเป็นตระกูล **`Prompt`** (`Light`, `Regular`, `Bold`, และ `Regular` เป็น `DroidSansFallback`) และรองรับการสลับเป็นตระกูลอื่น (เช่น `Kanit`, `Chakra Petch`) ผ่าน config รวมถึงรองรับการปรับ vertical metrics (หากทดสอบในเกมจริงแล้วพบการตัดขอบ)

## Consequences

- **ข้อดี:** ไม่ต้องลง UE 4.27.2, สลับทดลองฟอนต์ใหม่ได้ภายในไม่กี่วินาที, รักษาไอคอนในเกมและระดับน้ำหนัก Light/Regular/Bold ได้ครบ, สระ/วรรณยุกต์จัดวางผ่าน HarfBuzz ได้ถูกต้อง
- **ข้อแลกเปลี่ยน:** ลักษณะตัวอักษรภาษาอังกฤษจะเปลี่ยนจาก `NDAstroneer` เป็นชุดฟอนต์ใหม่ (เลือก `Prompt`/`Kanit` เพราะทรง Geometric Sans-Serif เข้ากับสไตล์ของเกม หากต้องการคงอังกฤษเดิมในอนาคตสามารถทำ Hybrid Font Merge ด้วย `fontTools` เพิ่มได้)
