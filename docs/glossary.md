# ASTRONEER Thai Mod — Domain & Terminology Glossary

เอกสารนี้แบ่งเป็น 2 ส่วน:
1. **Domain Model & Modding Glossary** — ศัพท์เทคนิคของสถาปัตยกรรมม็อดและการสร้างไฟล์ (ใช้เป็นภาษากลางใน Spec, ADRs และ Tickets)
2. **ASTRONEER Thai Terminology Standard** — คลังคำศัพท์ภาษาไทยมาตรฐานสำหรับการแปลตัวเกม ASTRONEER (ใช้คุมความสม่ำเสมอข้ามทุก Namespace)

---

## ส่วนที่ 1: Domain Model & Modding Glossary

| คำศัพท์ (Term) | ความหมายในโปรเจกต์นี้ |
|---|---|
| **Base Pak** | ไฟล์แพ็กเกจหลักที่มากับตัวเกมต้นฉบับ (`pakchunk0-WindowsNoEditor.pak`) โปรเจกต์ของเราอ่านอย่างเดียว (Read-only) ห้ามแก้ไขทับโดยตรง |
| **Patch Pak (`_P.pak`)** | ไฟล์ `.pak` ที่ลงท้ายชื่อด้วย `_P.pak` (เช่น `000-AstroneerThai-0.1.0_P.pak`) ซึ่ง Unreal Engine 4.27 จะโหลดมาทับไฟล์ที่ path ตรงกันใน Base Pak โดยอัตโนมัติ |
| **Pak v11** | รูปแบบไบนารีของไฟล์ `.pak` ใน Unreal Engine 4.27 (ไม่เข้ารหัสใน ASTRONEER, บีบอัด Zlib, ไม่มี IoStore `.utoc`/`.ucas`) |
| **Locres v3** | รูปแบบไบนารีไฟล์ตารางข้อความแปลของ Unreal Engine 4 (`Game.locres`) ประกอบด้วยส่วน Header + ดัชนี Namespace/Key/Hash + String Array |
| **Hash Preservation** | เทคนิคการคอมไพล์ `Game.locres` ใหม่โดยคงค่า `NamespaceHash`, `KeyHash` และ `SourceStringHash` จากต้นฉบับไว้ทุกไบต์ แล้วเขียนใหม่เฉพาะตาราง String Array แบบ UTF-16LE |
| **Runtime Font Face (`.ufont`)** | ไฟล์ฟอนต์ TrueType ดิบ (`.ttf`) ที่ Unreal Engine เก็บไว้คู่กับ `UFontFace` `.uasset`/`.uexp` เพื่อโหลดเข้า HarfBuzz ในขณะรันเกม (`NDAstroneer-Light_V2`, `NDAstroneer-Regular_V2`, `NDAstroneer-Bold_V2`, `DroidSansFallback`) |
| **Composite Font** | แอสเซตฟอนต์หลักของเกม (`AstroneerFont`) ที่เชื่อม Default Typeface (Light/Regular/Bold) และ Fallback Typeface เข้ากับ Runtime Font Face `.ufont` |
| **HarfBuzz FullShaping** | ระบบจัดเรียงตัวอักษรในเอนจิน (`hb_shape`) ที่ทำหน้าที่วางตำแหน่งสระบน/ล่างและวรรณยุกต์ภาษาไทยให้ถูกต้องตามตาราง `GPOS`/`GSUB` ของไฟล์ `.ttf` |
| **ICU Break Iterator (`thaidict.dict`)** | พจนานุกรมตัดคำภาษาไทยของไลบรารี ICU ภายในเกม ใช้สำหรับตัดคำขึ้นบรรทัดใหม่อัตโนมัติในข้อความยาว |
| **Culture Target** | รหัสภาษาที่ Patch Pak นำไปวางทับ (ใน v1 กำหนดค่าเริ่มต้นเป็น `en` เพื่อเปิดเกมเป็นภาษาไทยทันที) |
| **Namespace Translation Catalog** | ชุดไฟล์ JSON ที่เก็บข้อความแปลแยกตาม Localization Namespace ของเกม โดยแต่ละรายการมี `key`, `source`, `target` และ `status` (`todo` / `draft` / `reviewed`) |
| **QA Gate** | ขั้นตอนตรวจสอบอัตโนมัติก่อนคอมไพล์ `.locres` เพื่อบล็อกข้อผิดพลาดของตัวแปร `{...}`, แท็ก `<...>`, การขึ้นบรรทัดใหม่ `\n` และแจ้งเตือนข้อความที่ยาวเกินกรอบ UI |
| **Patch Diff Sync** | กระบวนการแตกข้อความจาก Base Pak เวอร์ชันใหม่แล้วเทียบผลต่างกับ Namespace Translation Catalog เดิม เพื่อรักษาคำแปลที่ทำเสร็จแล้วและทำเครื่องหมายเฉพาะคีย์ที่เพิ่มหรือเปลี่ยนต้นฉบับ |
| **AstroModLoader Metadata** | ไฟล์ `metadata.json` ที่แพ็กเข้าไปใน `_P.pak` พร้อมการตั้งชื่อแบบ `000-AstroneerThai-<version>_P.pak` เพื่อให้ใช้งานร่วมกับ AstroModLoader และระบบจัดการม็อดได้มาตรฐาน |

---

## ส่วนที่ 2: ASTRONEER Thai Terminology Standard (คลังศัพท์มาตรฐาน)

### กฎการแปลหลัก (Style Rules)
1. **โทนภาษา:** สำรวจอวกาศ ขุดทรัพยากร แซนด์บ็อกซ์เอาชีวิตรอด สร้างฐานและยานพาหนะ — กระชับ ชัดเจน เป็นธรรมชาติ
2. **ชื่อไอเทม/สิ่งปลูกสร้าง:** แปลเป็นภาษาไทยตามหน้าที่ **ไม่ใส่วงเล็บภาษาอังกฤษต่อท้าย** เพื่อป้องกันข้อความล้นแผงควบคุม 3D และ Tooltip
3. **คำที่ไม่แปล (Preserve Verbatim):**
   - ตัวแปรและแท็กทั้งหมด เช่น `{0}`, `{1}`, `{itemName}`, `{planet}`, `<exo_request_module>`, `<UNSET>`
   - ตัวย่อทางเทคนิคและหน่วยสากล: `RTG`, `QT-RTG`, `VTOL`, `EXO`, `U/s`, `FPS`, `GPU`, `FOV`
4. **ชื่อเฉพาะ:** ชื่อดาวเคราะห์และแบรนด์ในเรื่อง (`EXO Dynamics`) ทับศัพท์ไทยหรือคงตัวอักษรตามตารางด้านล่าง

---

### 1. ดาวเคราะห์และดวงจันทร์ (Planets & Moons)

| English | ภาษาไทยมาตรฐาน | หมายเหตุ |
|---|---|---|
| Sylva | ซิลวา | ดาวเริ่มต้น |
| Desolo | เดโซโล | ดวงจันทร์ของซิลวา |
| Calidor | คาลิดอร์ | ดาวทะเลทราย |
| Vesania | เวซาเนีย | ดาวป่าแปลกประหลาด |
| Novus | โนวัส | ดวงจันทร์ของเวซาเนีย |
| Glacio | กลาซิโอ | ดาวน้ำแข็ง |
| Atrox | อาทรอกซ์ | ดาวพิษความเสี่ยงสูง |
| Aeoluz | เอโอลุซ | ดาวใน DLC Glitchwalkers |

### 2. ทรัพยากรและแร่ (Resources & Gases)

| English | ภาษาไทยมาตรฐาน | หมวดหมู่ |
|---|---|---|
| Organic | สารอินทรีย์ | ทรัพยากรธรรมชาติ |
| Compound | คอมพาวด์ | ทรัพยากรธรรมชาติ |
| Resin | เรซิน | ทรัพยากรธรรมชาติ |
| Clay | ดินเหนียว | ทรัพยากรธรรมชาติ |
| Quartz | ควอตซ์ | ทรัพยากรธรรมชาติ |
| Graphite | แกรไฟต์ | ทรัพยากรธรรมชาติ |
| Ammonium | แอมโมเนียม | ทรัพยากรธรรมชาติ |
| Laterite | แลเทอไรต์ | แร่ดิบ (→ อะลูมิเนียม) |
| Sphalerite | สฟาเลอไรต์ | แร่ดิบ (→ สังกะสี) |
| Wolframite | วุลแฟรไมต์ | แร่ดิบ (→ ทังสเตน) |
| Malachite | มาลาไคต์ | แร่ดิบ (→ ทองแดง) |
| Hematite | ฮีมาไทต์ | แร่ดิบ (→ เหล็ก) |
| Titanite | ไททาไนต์ | แร่ดิบ (→ ไทเทเนียม) |
| Lithium | ลิเทียม | ทรัพยากรธรรมชาติ |
| Astronium | แอสโทรเนียม | แร่หายาก |
| Aluminum | อะลูมิเนียม | แร่หลอม |
| Zinc | สังกะสี | แร่หลอม |
| Copper | ทองแดง | แร่หลอม |
| Tungsten | ทังสเตน | แร่หลอม |
| Iron | เหล็ก | แร่หลอม |
| Titanium | ไทเทเนียม | แร่หลอม |
| Carbon | คาร์บอน | แร่หลอม |
| Ceramic | เซรามิก | แร่หลอม |
| Glass | แก้ว | แร่หลอม |
| Plastic | พลาสติก | วัสดุสังเคราะห์ |
| Rubber | ยาง | วัสดุสังเคราะห์ |
| Silicon | ซิลิคอน | วัสดุสังเคราะห์ |
| Explosive Powder | ดินระเบิด | วัสดุสังเคราะห์ |
| Tungsten Carbide | ทังสเตนคาร์ไบด์ | วัสดุสังเคราะห์ |
| Titanium Alloy | ไทเทเนียมอัลลอย | วัสดุสังเคราะห์ |
| Graphene | กราฟีน | วัสดุสังเคราะห์ |
| Diamond | เพชร | วัสดุสังเคราะห์ |
| Hydrazine | ไฮดราซีน | เชื้อเพลิง/สารเคมี |
| Nanocarbon Alloy | นาโนคาร์บอนอัลลอย | วัสดุสังเคราะห์ขั้นสูง |
| Hydrogen | ไฮโดรเจน | ก๊าซ |
| Nitrogen | ไนโตรเจน | ก๊าซ |
| Argon | อาร์กอน | ก๊าซ |
| Methane | มีเทน | ก๊าซ |
| Sulfur | ซัลเฟอร์ | ก๊าซ |
| Helium | ฮีเลียม | ก๊าซ |

### 3. อุปกรณ์ สิ่งปลูกสร้าง และยานพาหนะ (Equipment, Base & Vehicles)

| English | ภาษาไทยมาตรฐาน | หมายเหตุ |
|---|---|---|
| Byte / Bytes | ไบต์ | หน่วยวิจัย |
| EXO Dynamics | EXO Dynamics | คงชื่อแบรนด์ |
| Astroneer | แอสโทรเนียร์ | นักสำรวจอวกาศ |
| Terrain Tool | เครื่องปรับภูมิประเทศ | อุปกรณ์ขุด/ถมดิน |
| Backpack | เป้สะพายหลัง | — |
| Tether | สายเชื่อมออกซิเจน | — |
| Oxygenator | เครื่องผลิตออกซิเจน | — |
| Small / Medium / Large Printer | เครื่องพิมพ์ขนาดเล็ก / กลาง / ใหญ่ | — |
| Smelting Furnace | เตาหลอม | — |
| Soil Centrifuge | เครื่องปั่นแยกดิน | — |
| Chemistry Lab | ห้องแล็บเคมี | — |
| Atmospheric Condenser | เครื่องควบแน่นบรรยากาศ | — |
| Research Chamber | ห้องวิจัย | — |
| Trade Platform | แพลตฟอร์มการค้า | — |
| Shredder | เครื่องย่อยสลาย | — |
| Solar Panel | แผงโซลาร์เซลล์ | — |
| Wind Turbine | กังหันลม | — |
| RTG / QT-RTG | RTG / QT-RTG | คงตัวย่อสากล |
| Tractor | รถแทรกเตอร์ | — |
| Buggy | รถบักกี้ | — |
| Medium / Large Rover | รถสำรวจขนาดกลาง / ใหญ่ | — |
| Solid-Fuel Thruster | เครื่องขับดันเชื้อเพลิงแข็ง | — |
| Hydrazine Thruster | เครื่องขับดันไฮดราซีน | — |
| Small / Medium / Large Shuttle | กระสวยอวกาศขนาดเล็ก / กลาง / ใหญ่ | — |
| VTOL | ยาน VTOL | คงตัวย่อ VTOL |
| Hoverboard | โฮเวอร์บอร์ด | — |
| Landing Pad | ลานจอดยาน | — |
| Shelter | ที่พักพิง | — |

### 4. คำศัพท์ UI และระบบเกม (Common UI & System Terms)

| English | ภาษาไทยมาตรฐาน |
|---|---|
| New Game | เกมใหม่ |
| Load Game | โหลดเกม |
| Save Game | บันทึกเกม |
| Settings | ตั้งค่า |
| Controls | การควบคุม |
| Graphics | กราฟิก |
| Audio | เสียง |
| Co-op / Multiplayer | เล่นหลายคน / Co-op |
| Astropedia | สารานุกรมอวกาศ |
| Mission Log | บันทึกภารกิจ |
| Power | พลังงาน |
| Oxygen | ออกซิเจน |
| Storage | ช่องเก็บของ |
| Slot | สล็อต |
| Tier | ระดับขนาด |
| Unlock | ปลดล็อก |
| Print | พิมพ์ |
| Craft | สร้าง |
| Smelt | หลอม |
| Research | วิจัย |
| Package | แพ็กเก็บ |
| Unpack | แกะใช้งาน |

*(หมายเหตุ: ตารางศัพท์จะถูกอัปเดตเพิ่มเติมต่อเนื่องระหว่างการทำ Ticket 06–09 เมื่อพบคำศัพท์เฉพาะในแต่ละ Namespace)*
