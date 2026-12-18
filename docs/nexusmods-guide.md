# คู่มืออัปเดตหน้าม็อดบน NexusMods (`astroneer-thai`)

เอกสารนี้รวมข้อความและค่าตั้งค่าสำหรับนำไปวางบนหน้าแก้ไขม็อด [NexusMods #250](https://www.nexusmods.com/astroneer/mods/250?tab=description) เพื่อแก้ปัญหา Markdown แสดงผลไม่ถูกต้องและเพิ่มรายละเอียดให้ครบถ้วน

---

## 1. แท็บ General → Details

| ช่องข้อมูล | ค่าที่แนะนำ | หมายเหตุ |
|---|---|---|
| **Mod Name** | `ASTRONEER Thai Localization (ภาษาไทย)` | อ่านง่ายและค้นหาเจอได้ทั้งภาษาไทยและอังกฤษ (แทนชื่อ slug `astroneer-thai` เดิม) |
| **Category** | `Miscellaneous` | คงเดิม |
| **Mod version** | `1.0.0` | ปรับให้ตรงกับชื่อไฟล์ `000-AstroneerThai-1.0.0_P.pak` |

### Short description (ไม่เกิน 350 ตัวอักษร)

```text
ม็อดแปลภาษาไทยสำหรับเกม ASTRONEER (1.45.1.0 Shipping บน Steam) แปลครบ 100% (6,450 ข้อความ / 95 หมวดหมู่) พร้อมฟอนต์ Prompt แสดงสระ-วรรณยุกต์ครบทั้งเมนู 2D และแผงควบคุม 3D | 100% Thai localization for ASTRONEER base game (Steam, DLCs untested).
```

---

## 2. แท็บ General → Full description (วิธีวาง BBCode)

> **สำคัญ:** ตัวแก้ไขของ NexusMods ไม่รองรับ Markdown (`**`, `` ` ``, ```` ``` ````) จึงทำให้หน้าเดิมแสดงสัญลักษณ์เหล่านั้นออกมาตรงๆ

1. เปิดหน้าแก้ไขม็อดแท็บ **General** เลื่อนลงมาที่ช่อง **Full description**
2. ลบข้อความเก่าทั้งหมดออก
3. คลิกปุ่ม **`[]`** ที่มุมขวาของแถบเครื่องมือ (ข้างปุ่มขยายหน้าจอ) เพื่อสลับเข้าโหมด **BBCode Source**
4. คัดลอกเนื้อหาทั้งหมดจากไฟล์ [`nexusmods-description.bbcode`](nexusmods-description.bbcode) มาวางลงไป
5. กดปุ่ม **`[]`** อีกครั้งเพื่อสลับกลับมาดูตัวอย่างการจัดรูปแบบ (Preview) แล้วกด **Save**

---

## 3. แท็บ General → Translations and language

- **Language:** `Thai` *(คงเดิม)*
- **This is a translation of another mod:** ไม่ต้องติ๊ก *(คงเดิม เพราะแปลตัวเกมหลัก)*

---

## 4. แท็บ General → Tags & Generative AI usage

### Tags
- **Tags เดิมที่คงไว้:** `Translation`, `AI Assisted`
- **Tags แนะนำเพิ่มเติม:** `User Interface`, `Quality of Life`

### Generative AI usage
- **Mod Content:** ติ๊ก `AI Assisted` *(คงเดิม)*
- **Media:** ไม่ต้องติ๊ก *(หากภาพหน้าจอทั้งหมดจับภาพจากตัวเกมจริง)*
- **Describe how AI assisted you:**

```text
AI-assisted initial batch translation anchored to a standardized Thai game glossary, followed by automated QA validation (placeholder, tag, and newline checks) and manual review.
```

---

## 5. แท็บ Permissions

เนื่องจากไฟล์ `000-AstroneerThai-1.0.0_P.pak` มีการรวมไฟล์ฟอนต์ **Prompt** ของ **Cadson Demak** (สัญญาอนุญาต **SIL Open Font License 1.1** ซึ่งอนุญาตให้แจกจ่ายร่วมกับม็อดได้โดยต้องระบุเครดิต) จึงแนะนำให้ตั้งค่าดังนี้:

- **Third-party content:** เปลี่ยนเป็น `Yes` *(เพื่อความถูกต้องโปร่งใสตามกฎ NexusMods เนื่องจากมีฟอนต์ Prompt รวมอยู่ในไฟล์ม็อด)* หรือระบุรายละเอียดให้ชัดเจนในช่อง **Credits**
- **Credits:**

```text
- Prompt Font (Light / Regular / Bold) by Cadson Demak — Licensed under SIL Open Font License 1.1 (bundled as runtime font faces)
- repak by truman (MIT / Apache-2.0) — Used in the build pipeline to package the UE 4.27 _P.pak archive
- Source Code, Glossary & Translation Catalog: https://github.com/VerginEvil/astroneer-thai-mod
```

- **Permission settings:** `Use recommended settings` *(คงเดิม)*
