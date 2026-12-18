# ASTRONEER ภาษาไทย (Thai Localization Mod)

![ASTRONEER ภาษาไทย (Thai Localization Mod)](img/ASTRONEER-Thai.png)

ม็อดแปลภาษาไทยสำหรับเกม **ASTRONEER (`1.45.1.0 Shipping` บน Steam)** แปลครบ **100%** (`6,450` ข้อความ / `95` หมวดหมู่) พร้อมฟอนต์ภาษาไทย **Prompt** (Light / Regular / Bold) ที่แสดงสระและวรรณยุกต์ครบถ้วนทั้งเมนู 2D และหน้าจอควบคุม 3D ในเกม

## ดาวน์โหลดม็อด (Download)

- **สำหรับผู้เล่น:** ดาวน์โหลดไฟล์ `000-AstroneerThai-1.0.0_P.pak` ได้ที่หน้า **[GitHub Releases ล่าสุด](https://github.com/VerginEvil/astroneer-thai-mod/releases/latest)** *(หรือดูทุกเวอร์ชันที่ [Releases](https://github.com/VerginEvil/astroneer-thai-mod/releases))*
- ดาวน์โหลดเฉพาะไฟล์ **`000-AstroneerThai-..._P.pak`** จากหัวข้อ **Assets** ในหน้า Releases *(ไม่ต้องกด `Code → Download ZIP` เพราะไฟล์ม็อดสำเร็จรูปไม่ได้เก็บอยู่ในซอร์สโค้ด)*

---

## วิธีติดตั้งสำหรับผู้เล่น (Installation)

### วิธีที่ 1: Copy วางไฟล์เดียว (แนะนำ — ง่ายที่สุด)

1. **ดาวน์โหลด** ไฟล์ `000-AstroneerThai-1.0.0_P.pak` จากหน้า [Releases](https://github.com/VerginEvil/astroneer-thai-mod/releases/latest)
2. **เปิดโฟลเดอร์เกมบน Steam:**
   - เปิดโปรแกรม **Steam** → คลิกขวาที่เกม **ASTRONEER**
   - เลือก **จัดการ (Manage)** → **เปิดดูไฟล์ภายในเครื่อง (Browse local files)**
3. เข้าไปที่โฟลเดอร์ **`Astro` → `Content` → `Paks`**
   *(ตัวอย่างพาธ: `...\SteamLibrary\steamapps\common\ASTRONEER\Astro\Content\Paks\`)*
4. **Copy ไฟล์ `000-AstroneerThai-1.0.0_P.pak` มาวางในโฟลเดอร์ `Paks`** (ไม่ต้องแตกไฟล์ ไม่ต้องแก้ไฟล์เดิม)

   ```text
   ASTRONEER/
   └── Astro/
       └── Content/
           └── Paks/
               ├── pakchunk0-WindowsNoEditor.pak   <-- ไฟล์เกมเดิม (คงไว้ตามปกติ)
               └── 000-AstroneerThai-1.0.0_P.pak   <-- วางไฟล์ม็อดตรงนี้
   ```

5. **เปิดเกมผ่าน Steam ตามปกติ** *(ไม่ต้องตั้ง Launch Options และใช้ภาษาในเกมเป็น **English** ค่าเริ่มต้น)*

> **ตรวจสอบว่าติดตั้งสำเร็จ:** เข้าเกมแล้วหน้าเมนูหลัก เมนูตั้งค่า และชื่อไอเทม/ทรัพยากรจะแสดงเป็นภาษาไทยทันที

### วิธีที่ 2: ติดตั้งผ่าน AstroModLoader

1. ดาวน์โหลดไฟล์ `000-AstroneerThai-1.0.0_P.pak` จากหน้า [Releases](https://github.com/VerginEvil/astroneer-thai-mod/releases/latest)
2. นำไฟล์ `.pak` เข้าโปรแกรม **AstroModLoader** แล้วกดเปิดใช้งาน/ซิงก์ม็อดตามปกติ *(ไฟล์ม็อดตั้งชื่อลำดับ `000-..._P.pak` และฝัง `metadata.json` schema v2 ไว้พร้อมแล้ว)*

---

## วิธีถอดม็อด (Clean Uninstall)

- ลบเฉพาะไฟล์ `000-AstroneerThai-*_P.pak` ออกจากโฟลเดอร์ `Astro\Content\Paks\` *(คงไฟล์ `pakchunk0-WindowsNoEditor.pak` ไว้เสมอ)*
- เปิดเกมใหม่ ตัวเกมจะกลับเป็นภาษาอังกฤษต้นฉบับ 100%

## คำถามที่พบบ่อย (FAQ)

- **ต้องเปลี่ยนภาษาในเมนูเกมไหม?** ไม่ต้อง ม็อดนี้แทนที่ภาษา **English** (ค่าเริ่มต้น) ให้แสดงเป็นภาษาไทยอัตโนมัติ หากเคยตั้งเกมเป็นภาษาอื่น ให้ปรับกลับเป็น **English**
- **เล่น Co-op กับเพื่อนที่ไม่ได้ลงม็อดได้ไหม?** ได้ ม็อดนี้ทำงานฝั่งผู้เล่น (`client`) ลงคนเดียวก็เห็นภาษาไทยได้โดยเพื่อนไม่จำเป็นต้องลง
- **ถ้าเกมอัปเดตแพตช์ใหญ่แล้วมีปัญหา?** ให้ลบไฟล์ `000-AstroneerThai-*_P.pak` ออกจากโฟลเดอร์ `Paks` ก่อน แล้วรออัปเดตม็อดเวอร์ชันใหม่

---

## สำหรับผู้พัฒนาและผู้ร่วมแปล (Maintainer & Build Pipeline)

โปรเจกต์แยกออกจากโฟลเดอร์ติดตั้งเกมบน Steam อย่างสมบูรณ์ (อ่าน `pakchunk0-WindowsNoEditor.pak` แบบ read-only)

### การเตรียมสภาพแวดล้อม

1. ติดตั้ง **Python 3.11+** และติดตั้งแพ็กเกจในโหมดพัฒนา (แนะนำ) เพื่อให้เรียกคำสั่ง `astroneer-thai` หรือ `python -m astroneer_thai.cli` ได้ทันที:

   ```powershell
   pip install -e .
   ```

   *(หากไม่ติดตั้งแบบ editable ให้ตั้งค่า `$env:PYTHONPATH = "src"` ก่อนรัน `python -m astroneer_thai.cli ...`)*
2. ตรวจสอบพาธเกมใน [`config.toml`](config.toml) (`install_dir`) ให้ตรงกับเครื่องของคุณ และตรวจสอบว่ามี [`tools/repak.exe`](tools/repak.exe)

### คำสั่ง CLI หลัก

```powershell
# ตรวจสอบสถานะการแปลใน catalog
python -m astroneer_thai.cli stats

# ตรวจสอบฟอนต์ไทยและ repak
python -m astroneer_thai.cli audit-fonts

# แตก Game.locres จาก Base Pak เป็น Namespace JSON Catalog (หรือ patch-diff sync หลังเกมอัปเดต)
python -m astroneer_thai.cli extract

# ตรวจสอบคุณภาพคำแปล (QA Gate)
python -m astroneer_thai.cli validate

# สร้างไฟล์ _P.pak ลงใน dist/
python -m astroneer_thai.cli build

# คัดลอก / ลบ _P.pak ในโฟลเดอร์เกม Steam อัตโนมัติ
python -m astroneer_thai.cli deploy
python -m astroneer_thai.cli clean
```

รันชุดทดสอบอัตโนมัติด้วย `pytest`

### เอกสารกำกับโปรเจกต์ (Governance & Specs)

- [Specification](docs/spec.md) — ขอบเขต ข้อกำหนด และเงื่อนไขการทดสอบ
- [Master Implementation Plan & QA Checklist](docs/plan.md) — แผนการดำเนินงาน 3 เฟส และรายการตรวจสอบในเกมจริง
- [Domain & ASTRONEER Thai Terminology Glossary](docs/glossary.md) — ศัพท์เทคนิคและคลังศัพท์ภาษาไทยมาตรฐาน
- Architecture Decision Records (ADRs):
  - [ADR 0001: Project Isolation and Workspace Boundary](docs/adr/0001-project-isolation-and-workspace-boundary.md)
  - [ADR 0002: Culture Activation Strategy (Overwrite `en` in v1)](docs/adr/0002-culture-activation-overwrite-en-v1.md)
  - [ADR 0003: Automated Python + `repak` Pipeline and Hash-Preserving Locres v3 Compiler](docs/adr/0003-automated-python-repak-pipeline-and-hash-preserving-locres.md)
  - [ADR 0004: Direct Runtime `.ufont` Replacement Without Unreal Engine 4.27.2](docs/adr/0004-direct-runtime-ufont-replacement-without-ue4.md)
  - [ADR 0005: Namespace JSON Catalog, QA Gate, Patch Diff Sync & AML Packaging](docs/adr/0005-namespace-json-catalog-qa-gate-and-aml-packaging.md)
