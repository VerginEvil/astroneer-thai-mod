# ASTRONEER Thai Localization Mod & Build Pipeline

ม็อดแปลภาษาไทยและระบบสร้างแพ็กเกจอัตโนมัติ (Automated Build Pipeline) สำหรับเกม **ASTRONEER (`1.45.1.0 Shipping`)** โดยแยกโปรเจกต์ออกจากโฟลเดอร์ติดตั้งเกมบน Steam อย่างสมบูรณ์

## เอกสารกำกับโปรเจกต์ (Governance & Specs)

- [Specification](docs/spec.md) — ขอบเขต ข้อกำหนด และเงื่อนไขการทดสอบ
- [Master Implementation Plan & QA Checklist](docs/plan.md) — แผนการดำเนินงาน 3 เฟส และรายการตรวจสอบในเกมจริง
- [Domain & ASTRONEER Thai Terminology Glossary](docs/glossary.md) — ศัพท์เทคนิคและคลังศัพท์ภาษาไทยมาตรฐาน
- Architecture Decision Records (ADRs):
  - [ADR 0001: Project Isolation and Workspace Boundary](docs/adr/0001-project-isolation-and-workspace-boundary.md)
  - [ADR 0002: Culture Activation Strategy (Overwrite `en` in v1)](docs/adr/0002-culture-activation-overwrite-en-v1.md)
  - [ADR 0003: Automated Python + `repak` Pipeline and Hash-Preserving Locres v3 Compiler](docs/adr/0003-automated-python-repak-pipeline-and-hash-preserving-locres.md)
  - [ADR 0004: Direct Runtime `.ufont` Replacement Without Unreal Engine 4.27.2](docs/adr/0004-direct-runtime-ufont-replacement-without-ue4.md)
  - [ADR 0005: Namespace JSON Catalog, QA Gate, Patch Diff Sync & AML Packaging](docs/adr/0005-namespace-json-catalog-qa-gate-and-aml-packaging.md)

## การติดตั้งและถอดม็อดสำหรับผู้เล่น (Player Installation)

### วิธีที่ 1: วางไฟล์ `_P.pak` เอง (Manual Drop-In)
1. ดาวน์โหลดไฟล์ `000-AstroneerThai-<version>_P.pak`
2. นำไปวางในโฟลเดอร์ Paks ของเกม:
   `SteamLibrary\steamapps\common\ASTRONEER\Astro\Content\Paks\`
3. เปิดเกมผ่าน Steam ตามปกติ (ไม่ต้องตั้งค่า Launch Options ใดๆ) เกมจะแสดงผลเป็นภาษาไทยทันที

### วิธีที่ 2: ติดตั้งผ่าน AstroModLoader
- นำเข้าไฟล์ `000-AstroneerThai-<version>_P.pak` ใน AstroModLoader (ไฟล์แนบ `metadata.json` schema v2 และตั้งชื่อตามมาตรฐานแล้ว)

### การถอดม็อด (Clean Uninstall)
- ลบเฉพาะไฟล์ `000-AstroneerThai-*_P.pak` ออกจากโฟลเดอร์ `Astro\Content\Paks\` (ห้ามลบ `pakchunk0-WindowsNoEditor.pak`) เกมจะกลับเป็นภาษาอังกฤษต้นฉบับ 100%

## คำสั่งสำหรับผู้พัฒนา (Maintainer CLI)

```powershell
# ตรวจสอบฟอนต์และเครื่องมือ
python -m astroneer_thai.cli audit-fonts

# แตก Game.locres จาก Base Pak เป็น Namespace JSON Catalog (95 ไฟล์)
python -m astroneer_thai.cli extract

# ตรวจสอบคุณภาพคำแปล (QA Gate)
python -m astroneer_thai.cli validate

# สร้างไฟล์ _P.pak
python -m astroneer_thai.cli build

# ติดตั้ง/ถอดม็อดลงโฟลเดอร์เกม Steam
python -m astroneer_thai.cli deploy
python -m astroneer_thai.cli clean
```
