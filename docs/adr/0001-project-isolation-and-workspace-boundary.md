# ADR 0001: Project Isolation and Workspace Boundary

- **Status:** Accepted
- **Date:** 2026-12-14

## Context

โฟลเดอร์ติดตั้งเกม ASTRONEER (`d:\SteamLibrary\steamapps\common\ASTRONEER`) อยู่ภายใต้การจัดการของ Steam เมื่อเกมออกแพตช์หรือผู้เล่นกด Verify Integrity of Game Files ไฟล์ที่เพิ่มหรือแก้ไขในโฟลเดอร์เกมอาจถูกเขียนทับหรือลบ รวมถึงทำให้ไม่สามารถใช้ Git version control กับโค้ดและไฟล์แปลได้อย่างปลอดภัย

## Decision

แยกโปรเจกต์ทั้งหมด (สคริปต์ pipeline, งานแปล, ฟอนต์, เอกสาร ADR/Glossary/Plan, และชุดทดสอบ) ออกมาสร้างเป็น Git repository อิสระที่ `d:\Projects\astroneer-thai-mod` โดยให้โฟลเดอร์ติดตั้งเกมบน Steam เป็น **Read-only Input** ในขั้นตอนการแตกไฟล์ และเข้าถึงโฟลเดอร์ `Paks` ของเกมเฉพาะคำสั่ง `deploy` และ `clean` เพื่อคัดลอกหรือลบไฟล์ `*_P.pak` ที่โปรเจกต์จัดการเท่านั้น

## Consequences

- **ข้อดี:** งานแปลและประวัติ Git ปลอดภัยจากการอัปเดตเกม, สามารถทำ CI/test อัตโนมัติและแบ่งปันโปรเจกต์ได้สะอาด
- **ข้อแลกเปลี่ยน:** ต้องใช้คำสั่ง deploy เพื่อนำ `_P.pak` ไปทดสอบในเกมแทนการแก้ไขในโฟลเดอร์เกมโดยตรง
