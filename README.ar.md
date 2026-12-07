# Code Atlas (`code-atlas`)

[English](README.md) | [العربية](README.ar.md)

**ذكاء معماري حي وتراكمي وموفّر للتوكنز لفرق البرمجة المدعومة بالذكاء الاصطناعي.**

في عصر وكلاء البرمجة بالذكاء الاصطناعي، يُكتب الكود بسرعة تفوق قدرة البشر على مراجعته. يفقد المبرمجون تتبع الاعتماديات الخفية، ولا يعرف المختبرون (QA) ما الذي يجب اختباره فعلياً، ويعجز مدراء المشاريع عن ربط ميزات العمل بالملفات الحقيقية.

تحل مهارة **Code Atlas** هذه المشكلة عبر بناء مخزن رسم بياني تراكمي (`.code-atlas/graph.json`) يربط الميزات بالدوال والخدمات المصغرة والأحداث الخفية وتغطية الاختبارات والانحراف المعماري، مع توفير **90% إلى 97%** من استهلاك التوكنز.

---

## كيف تعمل المهارة؟ (محرك هجين من 3 طبقات)

1. **ماسح محلي بـ 0 توكنز (`scripts/scan_delta.py` أو `scripts/scan_delta.mjs`):** يحسب بصمات `SHA-256` للملفات، ويرصد المضاف والمعدل والمحذوف، ويستخرج توقيعات الدوال وأرقام الأسطر وروابط الأحداث محلياً. يعمل بـ **Python 3** أو **Node.js** أو عبر **Git مباشرة** في حال عدم توفرهما.
2. **مخزن تراكمي (`.code-atlas/graph.json`):** يدمج الفارق فقط (Delta) ويحذف العقد المهملة تلقائياً.
3. **مخرجات مخصصة لكل دور:** يولّد تقرير `CODE_ATLAS.md` (مع مخططات Mermaid)، ولوحة HTML تفاعلية بدون سيرفر (`.code-atlas/atlas.html`)، وشريحة سياق مصغرة (~500 توكن) في `.code-atlas/context-slice.json` لتغذية وكيل البرمجة في الجلسات القادمة.

---

## الأطر واللغات المدعومة

- **ABP Framework و ASP.NET Core:** تتبع الطبقات من `Controller` حتى `DbContext`، مع ربط `DistributedEventBus` (`*Eto`) و`MediatR` وكشف اختراق حدود الوحدات.
- **Next.js (App Router):** التمييز بين مكونات الخادم والعميل (`'use client'`) و`Server Actions` ومسارات API و`Prisma/Drizzle`.
- **Angular:** شجرة حقن التبعيات (`@Injectable` / `inject()`) والمسارات الكسولة و`Signals`/`NgRx` وكشف تجاوز مخزن الحالة.
- **Monorepos و Microservices (Go, Python, Protobuf, Kafka):** ربط عقود `.proto` و`OpenAPI` ومواضيع `Kafka`/`RabbitMQ` بين الخدمات.

---

## البدء السريع

### 1. التثبيت في وكيل البرمجة

انسخ مجلد `code-atlas/` إلى مجلد المهارات:

```bash
cp -r code-atlas ~/.claude/skills/code-atlas
# أو داخل المشروع:
cp -r code-atlas .cursor/skills/code-atlas
```

### 2. تشغيل الماسح المحلي (Python أو Node.js)

```bash
# عبر Python 3:
python3 scripts/scan_delta.py --root /path/to/your/project

# أو عبر Node.js 18+ (إذا لم يتوفر Python):
node scripts/scan_delta.mjs --root /path/to/your/project
```

### 3. الأتمتة التلقائية مع Git و GitHub (اختياري)

```bash
# تحديث الخريطة تلقائياً بعد كل Commit:
bash scripts/install_hooks.sh
```

---

## الرخصة

رخصة MIT — راجع [LICENSE](LICENSE).
