# ASTRONEER Thai Mod — Master Implementation Plan & QA Checklist

แผนการดำเนินงานแบ่งออกเป็น **10 Tracer-Bullet Tickets** ครอบคลุม 3 เฟสหลัก จนถึง Release `v1.0.0` (ครบทั้ง 6,450 คีย์ใน `Game.locres`)

## ภาพรวม 3 เฟสและลำดับการพึ่งพา (Dependency Graph)

```mermaid
flowchart TD
    T01["01: Foundation, ADRs, Glossary & Tooling"] --> T02["02: Phase 1 PoC — Thai Font + Menu Pak"]
    T02 --> T03["03: Full 95-Namespace Catalog, QA Gate & Patch Diff Sync"]
    T02 --> T05["05: Configurable Thai Font Switcher & Metrics Calibration"]
    T03 --> T04["04: Spreadsheet CSV Export / Import Round-Trip"]
    T03 --> T06["06: Phase 2A — Core UI, Menus, Controls & Tutorials"]
    T05 --> T06
    T03 --> T07["07: Phase 2B — Items, Resources, Planets & Vehicles"]
    T05 --> T07
    T06 --> T08["08: Phase 3A — Missions, DataLogs, Rails & Snails"]
    T07 --> T08
    T06 --> T09["09: Phase 3B — Cosmetics, Achievements & Remaining Keys"]
    T07 --> T09
    T08 --> T10["10: Release v1.0.0 QA, Leak Audit & Distribution Package"]
    T09 --> T10
```

## ตารางสรุปเฟสและ Tickets

| เฟส | Tickets | เป้าหมายหลัก | เวอร์ชัน `.pak` |
|---|---|---|---|
| **Setup** | `01` | เอกสารกำกับโปรเจกต์, โครงสร้าง Repo, `repak`, ฟอนต์ OFL `Prompt` | — |
| **Phase 1 (PoC)** | `02` | Pipeline ครบวงจรเส้นแรก: แปลเมนูหลัก + ฟอนต์ไทย + deploy/clean | `0.1.0_P.pak` |
| **Tooling Hardening** | `03`, `04`, `05` | Catalog ครบ 95 Namespaces, QA Gate, Patch Diff Sync, CSV, Font Switcher | — |
| **Phase 2 (Core Gameplay)** | `06`, `07` | UI/การตั้งค่า/บทช่วยสอน + ไอเทม/แร่/ดาว/ฐาน/ยานพาหนะ ครบ | `0.2.0` → `0.3.0_P.pak` |
| **Phase 3 (Complete)** | `08`, `09` | ภารกิจ/DataLog/ราง/หอยทาก + คอสเมติก/Achievements ครบ 6,450 คีย์ (100%) | `0.4.0` → `1.0.0-rc1_P.pak` |
| **Release v1.0.0** | `10` | ทดสอบเล่นจริงทั้งเกม, เก็บตก `Engine.locres` ที่หลุด, แพ็กปล่อยใช้งาน | `1.0.0_P.pak` |

---

## Testing Seams (จุดทดสอบหลัก)

1. **Automated Build Pipeline Seam (`extract → validate → build`):**
   - รันกับไฟล์ `.pak` ต้นฉบับหรือ fixture แล้วแตก `_P.pak` กลับเพื่อตรวจ byte-exact hash preservation ของทุก key ใน `Game.locres` v3
   - ตรวจ UTF-16LE round-trip, ความครบถ้วนของตัวแปร `{...}` / `<...>` / `\n`, และตรวจตาราง `cmap` (อักษรไทย `U+0E01..U+0E5B` ครบ) + `GPOS`/`GSUB` ของไฟล์ `.ufont`
2. **Game Runtime Visual Seam (In-Game Visual QA Checklist):**
   - ทดสอบเปิดเกมจริงผ่าน Steam ด้วย `_P.pak` ที่ build ออกมาในแต่ละ milestone

---

## In-Game Visual QA Checklist (สำหรับตรวจในเกมจริง)

### A. การโหลดและฟอนต์ภาษาไทย (ตรวจตั้งแต่ Phase 1 PoC)
- [ ] เกมบูตเข้าหน้าแรกเป็นภาษาไทยอัตโนมัติโดยไม่ต้องตั้งค่า Steam Launch Options
- [ ] ไม่มีตัวอักษร `□□□` หรืออักษรตกหล่นในหน้าเมนูหลักและหน้าตั้งค่า
- [ ] สระบน/ล่างและวรรณยุกต์เรียงซ้อนถูกต้องไม่ลอย/ไม่ทับกัน (ทดสอบคำเช่น `น้ำ`, `ที่ตั้ง`, `พื้นที่`, `เครื่องพิมพ์`, `เชื้อเพลิง`, `อ็อกซิเจน`)
- [ ] ความหนา 3 ระดับ (**Light**, **Regular**, **Bold**) แสดงความต่างของหัวข้อ ปุ่ม และข้อความอธิบายชัดเจน
- [ ] ไอคอนปุ่มจอย/คีย์บอร์ดและสัญลักษณ์ในเกมแสดงครบตามปกติ

### B. UI 2 มิติ และกรอบข้อความ (ตรวจใน Phase 2A และ 3B)
- [ ] ปุ่มกดเมนูหลัก เมนูหยุดเกม (Pause Menu) และการตั้งค่ากราฟิก/เสียง/ปุ่มควบคุม ไม่ล้นกรอบหรือถูกตัดคำขาด (`...`)
- [ ] หน้า Astropedia และบทช่วยสอน (Tutorial) ตัดคำขึ้นบรรทัดใหม่ด้วย ICU Thai word break ได้เป็นธรรมชาติ ไม่ฉีกกลางคำแปลกๆ
- [ ] ข้อความตัวแปรแบบไดนามิก (เช่น ชื่อผู้เล่น, ตัวเลขพลังงาน `U/s`, ปุ่มกด `{0}`) แสดงผลถูกต้องไม่ขึ้น `{...}` ค้าง

### C. แผงควบคุม 3 มิติ และเป้สะพายหลัง (ตรวจใน Phase 2B และ 3A)
- [ ] Tooltip เมื่อชี้ที่ทรัพยากร (เช่น เรซิน, คอมพาวด์, ควอตซ์) และสล็อตบนเป้สะพายหลัง (Backpack) อ่านชัดทั้งในที่สว่างและที่มืด
- [ ] แผงควบคุม **เครื่องพิมพ์ (Small/Medium/Large Printer)**, **แพลตฟอร์มการค้า (Trade Platform)**, และ **เครื่องควบแน่นบรรยากาศ (Atmospheric Condenser)** แสดงชื่อไอเทมและจำนวนทรัพยากรครบ ไม่ล้นจอโฮโลแกรม 3D
- [ ] **กระดานภารกิจ (Mission Board)** และ **DataLog** แสดงเนื้อหาหลายบรรทัดและแท็กไฮไลต์ได้ครบถ้วน อ่านสบายตา

### D. การถอดม็อด (Clean Uninstall)
- [ ] เมื่อรันคำสั่งถอดม็อด (ลบเฉพาะไฟล์ `000-AstroneerThai-*_P.pak`) แล้วเปิดเกมใหม่ เกมกลับเป็นภาษาอังกฤษต้นฉบับสมบูรณ์ 100% โดยไฟล์เกมหลักใน Steam ไม่เสียหาย
