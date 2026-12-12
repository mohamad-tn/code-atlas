<div dir="rtl">

# أطلس الكود (Code Atlas)

[English](README.md) | [العربية](README.ar.md)

**اعرف ما الذي قد يتأثر قبل الدمج.** أطلس الكود مهارة لوكلاء الذكاء الاصطناعي وأداة CLI بلا اعتماديات تشغيل خارجية. تبني خريطة اعتماد محلية وتدريجية للمستودع، وتساعد المبرمج والوكيل على الإجابة عن: «ما الملفات التي قد تتأثر بهذا التغيير؟ وما الاختبارات التي ينبغي تشغيلها؟» كما تساعد المبرمج الجديد على فهم المشروع حتى إن لم توجد تغييرات معلّقة.

[![CI](https://github.com/mohamad-tn/code-atlas/actions/workflows/ci.yml/badge.svg)](https://github.com/mohamad-tn/code-atlas/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/mohamad-tn/code-atlas)](https://github.com/mohamad-tn/code-atlas/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+ | Node 18+](https://img.shields.io/badge/runtime-Python%203.10%2B%20%7C%20Node%2018%2B-informational)
![Dependencies: 0](https://img.shields.io/badge/dependencies-0-success)

## ما الذي تحصل عليه؟

| الحاجة | ما يقدمه أطلس الكود |
| --- | --- |
| فهم المستودع أو تهيئة مبرمج جديد | تقرير تعريفي ولوحة تفاعلية تعمل دون إنترنت، حتى بلا تغييرات أو طلب دمج |
| معرفة نطاق تأثير ملف | الاعتمادات العكسية بحسب المسافة، بما فيها الاستيرادات ومراجع أنواع C# وروابط ناشري الأحداث ومستهلكيها التي اكتشفها المحلل |
| اختيار الاختبارات | ملفات الاختبار التي يصل إليها مسار اعتماد مكتشف، مع الملفات التي لا يصل إليها مسار اختبار؛ وهذا ليس قياسًا للتغطية |
| تزويد الوكيل بسياق مركز | الأمر `slice` يعرض ملخصًا موجزًا للملف واعتماداته ومستخدميه وأحداثه والتنبيهات التقديرية |
| مراجعة طلب دمج | إجراء GitHub آمن مع طلبات الدمج من النسخ المتفرعة، يعرض الأثر والاختبارات ودرجة مخاطر موثقة |
| فرض حدود معمارية | قواعد اختيارية في `code-atlas.boundaries.json` يمكن فحصها محليًا أو في CI |

أطلس الكود مسار تحليل قابل لإعادة الاستخدام، لا لوحة تُخترع من جديد مع كل طلب. ينشئ المحلل المحلي خريطة اعتماد من العلاقات التي يكتشفها ويحدّثها تدريجيًا داخل المستودع. تعيد CLI والمهارة والتقارير وCI استخدام البيانات والمخرجات المركزة نفسها؛ ويضيف الوكيل شرحًا يناسب المهمة. يستطيع المبرمج فتح روابط الملفات والتحقق من العلاقات غير المؤكدة في المصدر.

اللوحة تفاعلية ومتجاوبة، وتدعم العربية والإنجليزية واتجاه RTL، وتتضمن عدسات للأدوار، وبحثًا موحدًا بالمسار والرمز، واختصار `/` أو `Ctrl/⌘+K` للبحث، ومرشحات لأنواع العلاقات، ولوحات قابلة للطي ومخططًا موسعًا وأنماط عرض للسجل والمخاطر ومسارات الاختبار والتوجيه والتصدير. تحفظ تفضيلات الواجهة المسموح بها فقط في التخزين المحلي للمتصفح؛ ولا تحفظ الاستعلام أو الملف المحدد. جرّب [الديمو التفاعلي](https://mohamad-tn.github.io/code-atlas/demo/) أو راجع [مثال اللغات المتعددة](examples/polyglot/).

## تنزيل أطلس الكود

النسخة الموثقة هنا هي **v1.6.0**. توفر [صفحة الإصدارات](https://github.com/mohamad-tn/code-atlas/releases) ملفات تنزيل مرتبطة بإصدار محدد. يحتوي **ZIP المهارة** على المهارة وسكربتات التحليل، أما **ZIP المصدر** فيحتوي المستودع كاملًا، بما فيه الاختبارات وحزمة CLI. هذه ملفات مصدر وليست مُثبّتًا أصليًا أو ملفًا تنفيذيًا جاهزًا.

- [تنزيل ZIP المهارة للإصدار v1.6.0](https://github.com/mohamad-tn/code-atlas/releases/download/v1.6.0/code-atlas-skill-v1.6.0.zip)
- [تنزيل ZIP المصدر للإصدار v1.6.0](https://github.com/mohamad-tn/code-atlas/archive/refs/tags/v1.6.0.zip)
- [عرض جميع الإصدارات وملفات التحقق](https://github.com/mohamad-tn/code-atlas/releases)

ينشر سير الإصدار ملف `SHA256SUMS` إلى جانب ZIP المهارة. في Linux، بعد تنزيل الملفين إلى المجلد نفسه، تحقّق بالأمر `sha256sum -c SHA256SUMS`. في macOS استخدم `shasum -a 256 -c SHA256SUMS`. في Windows قارن القيمة المتوقعة في `SHA256SUMS` مع ناتج `(Get-FileHash .\code-atlas-skill-v1.6.0.zip -Algorithm SHA256).Hash`؛ لا تهم حالة الأحرف السداسية. نزّل الملفات من إصدار تثق به فقط.

## المتطلبات والأنظمة المدعومة

| الاستخدام | المتطلبات |
| --- | --- |
| تشغيل المحلل من ملفات المصدر | Python **3.10+** أو Node.js **18+**؛ بلا حزم تشغيل خارجية |
| مسح مستودع Git مع اختيار الملفات وفق قواعد Git أو استخدام `--since` | تثبيت Git وإتاحته عبر `PATH`؛ أما المسح الأساسي فيعمل خارج Git أيضًا |
| تثبيت CLI من مستودع GitHub باستخدام npm | Node.js 18+ وnpm وGit، واتصال إنترنت وقت التثبيت أو التحديث |
| تثبيت المهارة بواسطة `npx skills` | Node.js/npm واتصال إنترنت وقت التثبيت |
| مشغلات Windows | CMD أو PowerShell؛ يختار المشغّل Node.js 18+ أو Python 3.10+ المتاح |
| الخطاف الاختياري بعد الإيداع | Bash وGit؛ يعمل Git Bash على Windows. لا يثبت الخطاف مشغّلا CMD وPowerShell |

لا تنزّل الأداة اعتماديات ولا ترسل بيانات عند المسح وإنشاء التقارير محليًا. أما تنزيل الأداة وتثبيتها وتشغيل GitHub Actions فتحتاج اتصالًا بالشبكة. صُمم تنفيذا Node وPython لإنتاج بيانات متكافئة.

## تثبيت المهارة للوكيل

استخدم هذا الخيار كي يستدعي وكيل الذكاء الاصطناعي أطلس الكود كمهارة. أداة التثبيت العامة أسرع، لكنها تتطلب Node.js/npm. للحصول على إصدار محدد أو على جهاز بلا Node/npm، نزّل ZIP المهارة أعلاه وانسخ مجلد `code-atlas` إلى المسار المناسب.

| الوكيل | طريقة التثبيت أو الوجهة |
| --- | --- |
| أي وكيل متوافق | `npx skills add mohamad-tn/code-atlas` ثم اختر الوكيل عند الطلب |
| Claude Code كإضافة | نفّذ `/plugin marketplace add mohamad-tn/code-atlas` ثم `/plugin install code-atlas@code-atlas` داخل Claude Code |
| Claude Code يدويًا | للمستخدم: `~/.claude/skills/code-atlas`؛ للمشروع: `.claude/skills/code-atlas` |
| Cursor | للمستخدم: `~/.cursor/skills/code-atlas`؛ للمشروع: `.cursor/skills/code-atlas` |
| OpenAI Codex | للمستخدم: `~/.codex/skills/code-atlas`؛ للمشروع: `.agents/skills/code-atlas` |
| GitHub Copilot | للمشروع: `.github/skills/code-atlas` |

### تثبيت المهارة يدويًا من نسخة المستودع

**Linux / macOS (Bash):**

```bash
git clone --depth 1 --branch v1.6.0 https://github.com/mohamad-tn/code-atlas.git
mkdir -p "$HOME/.claude/skills"
cp -R code-atlas/skills/code-atlas "$HOME/.claude/skills/code-atlas"
```

غيّر الوجهة وفق الوكيل، أو استخدم مجلدًا داخل المشروع مثل `.agents/skills/code-atlas`. إذا نزّلت ZIP، فك ضغطه أولًا؛ يوجد مجلد المهارة `code-atlas` داخل الأرشيف.

**Windows PowerShell:**

```powershell
git clone --depth 1 --branch v1.6.0 https://github.com/mohamad-tn/code-atlas.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force ".\code-atlas\skills\code-atlas" "$HOME\.claude\skills\code-atlas"
```

للتثبيت داخل مشروع، انسخ إلى مسار المشروع المقابل مثل `.claude\skills\code-atlas` أو `.agents\skills\code-atlas` أو `.cursor\skills\code-atlas`. أعد تحميل الوكيل أو افتحه مجددًا إذا لم يتعرف على المهارة الجديدة. للتحديث اليدوي، استبدل مجلد `code-atlas` المثبت بنسخة الإصدار الجديد. ولإزالة التثبيت، احذف مجلد المهارة المثبت فقط. أما إضافة Claude Code فتُدار بأوامر `/plugin` داخل Claude Code.

## أول تشغيل: إنشاء خريطة للمستودع

يمكنك إنشاء خريطة تعريفية حتى دون تغيير الكود أو إنشاء طلب دمج. تثبيت مهارة الوكيل لا يثبت أمر CLI العام. ثبّت CLI في القسم التالي أولًا أو شغّل السكربتات من المصدر الذي نزّلته. ينشئ المسح مجلد `.code-atlas/` وملف `.code-atlas/.gitignore` إذا لم يكن موجودًا، ويحتوي افتراضيًا على `*` لتجاهل محتويات مجلد البيانات. لا يعدّل ملفات المصدر أو ملف `.gitignore` في جذر مستودعك. يكتب `render` أيضًا ملفَي `CODE_ATLAS.md` و`CODE_ATLAS.html` في الجذر. هذان التقريرَان غير مستثنيين تلقائيًا وقد يظهران في `git status`.

نفّذ الأوامر من داخل المستودع المراد تحليله. ابدأ ببناء الخريطة ثم أنشئ التقارير:

```sh
code-atlas scan --root .
code-atlas render --root . --lang ar
```

افتح `CODE_ATLAS.html` في المتصفح لاستكشاف اللوحة التفاعلية، أو اقرأ `CODE_ATLAS.md`. ابحث بالمسار أو الرمز من شريط البحث الموحد؛ اضغط `/` أو `Ctrl/⌘+K` للانتقال إليه، واضغط **Escape** لمسح البحث. تضيق مرشحات العلاقات الخريطة وتفاصيلها المباشرة دون تغيير بيانات المسح. يمكن طي قائمة الملفات ولوحة التفاصيل وتوسيع المخطط. تحفظ اللوحة اللغة والدور وطريقة عرض الخريطة والمرشحات وحالة اللوحات وأنماط عرض الأقسام محليًا؛ لكنها لا تحفظ الاستعلام أو الملف المحدد. لا يلزم وجود تغيير معلّق أو طلب دمج.

### اختر طريقة العمل

| المسار | طريقة العمل |
| --- | --- |
| يدوي دون وكيل | شغّل `scan` ثم `render`، وافتح `CODE_ATLAS.html` أو اقرأ `CODE_ATLAS.md`. استخدم `impact` و`slice` للسؤال عن ملف محدد. |
| بمساعدة وكيل | ثبّت المهارة في وكيل متوافق، ثم اطلب منه التهيئة أو تحليل الأثر أو مراجعة مسارات الاختبار أو تجهيز سياق مركز. يقرأ الوكيل `SKILL.md`، ويشغّل المحلل محليًا، ويقرأ آخر فرق مسح، ثم يستخدم `impact` أو `slice` عند الحاجة. ينشئ التقارير عندما تفيد الإنسان. |
| CI | استخدم إجراء GitHub لملخصات طلبات الدمج وفحص حدود المعمارية اختياريًا. |

لا يوجد أمر شرطة مائلة موحّد لكل المهارات؛ فكل مضيف يحدد طريقة اكتشافها واستدعائها. يدعم Claude Code الأمر `/code-atlas` للمهارة المثبتة، وقد يختارها تلقائيًا عندما تلائم المهمة. ويوفر GitHub Copilot في VS Code قائمة مهارات عند كتابة `/` أو يمكن أن تطلب من الوكيل استخدامها. راجع التوثيق الرسمي لـ[مهارات Claude Code](https://code.claude.com/docs/en/skills) و[مهارات VS Code](https://code.visualstudio.com/docs/agent-customization/agent-skills) و[معيار Agent Skills](https://agentskills.io/). أوامر `/plugin` أعلاه لتثبيت إضافة Claude Code أو إدارتها، وليست أمرًا عامًا لاستدعاء المهارة. أما `/code-review` فهو مثال لمهارة مضمّنة في Claude Code، وليس اسمًا بديلًا لأطلس الكود. إذا لم يوفر المضيف أمرًا كهذا، استخدم منتقي المهارات لديه أو اطلبها بلغة طبيعية بعد التأكد من تثبيتها.

### تثبيت CLI (اختياري)

المشروع **غير منشور في سجل npm**. ثبّت CLI مباشرة من وسم Git محدد (يتطلب npm وGit والإنترنت وقت التثبيت):

```sh
npm install --global git+https://github.com/mohamad-tn/code-atlas.git#v1.6.0
code-atlas --version
code-atlas scan --root .
code-atlas render --root . --lang ar
```

للتحديث، أعد الأمر مع رقم الوسم الأحدث المطلوب. لإزالة CLI العام نفّذ `npm uninstall --global code-atlas-repository`. إذا لم يتعرف الطرفيّة على `code-atlas` بعد التثبيت، افتح طرفية جديدة لتحديث `PATH`. اعرف بادئة npm العامة بالأمر `npm prefix -g`؛ يكون مجلد التنفيذ عادةً مجلد `bin` داخلها في Linux وmacOS، والبادئة نفسها غالبًا في Windows.

### التشغيل من المصدر دون تثبيت عام

من نسخة مستودع Code Atlas، حدّد مجلد البرامج النصية `A` وشغّل تنفيذ Python أو Node. استبدل المسار بمكان تنزيل/استخراج Code Atlas؛ ويظل `--root .` هو المستودع المراد تحليله.

**Linux / macOS (Bash أو Zsh):**

```bash
A="/path/to/code-atlas/skills/code-atlas/scripts"
python3 "$A/atlas.py" scan --root .
python3 "$A/atlas.py" render --root . --lang ar
# أو مع Node.js 18+: node "$A/atlas.mjs" scan --root .
```

**Windows CMD** (من داخل المستودع المراد تحليله):

```bat
call C:\path\to\code-atlas\skills\code-atlas\scripts\atlas.cmd scan --root .
call C:\path\to\code-atlas\skills\code-atlas\scripts\atlas.cmd render --root . --lang ar
```

**Windows PowerShell** (من داخل المستودع المراد تحليله):

```powershell
& "C:\path\to\code-atlas\skills\code-atlas\scripts\atlas.ps1" scan --root .
& "C:\path\to\code-atlas\skills\code-atlas\scripts\atlas.ps1" render --root . --lang ar
```

إذا فككت ZIP المهارة فقط بدل أرشيف المصدر الكامل، استخدم `C:\path\to\code-atlas\scripts\atlas.cmd` و`C:\path\to\code-atlas\scripts\atlas.ps1`؛ مجلد `code-atlas` في الأرشيف هو مجلد المهارة.

إذا منعت سياسة تنفيذ PowerShell تشغيل السكربت، استخدم عملية مؤقتة دون تغيير السياسة العامة للجهاز:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "C:\path\to\code-atlas\skills\code-atlas\scripts\atlas.ps1" scan --root .
```

يفحص مشغّلا Windows إصدارات البرامج: يختاران Node.js 18+ عند توفره، وإلا Python 3.10+ (`py -3` ثم `python`). ويتجاوزان أي إصدار غير مدعوم. إذا لم يتوفر أي إصدار مناسب، ثبّت أحد الإصدارات المذكورة أعلاه.

## أوامر CLI

تقبل الأوامر `--root PATH` (والافتراضي هو المجلد الحالي). استخدم `code-atlas --help` أو `code-atlas COMMAND --help` لعرض الخيارات.

```sh
code-atlas scan --root .                                  # بناء/تحديث الخريطة التدريجية
code-atlas render --root . --lang ar                      # التقارير واللوحة (استخدم en للإنجليزية)
code-atlas impact src/lib/cart.ts --root .                # الملفات المتأثرة والاختبارات المكتشفة
code-atlas slice src/lib/cart.ts --root .                 # سياق موجز لملف
code-atlas check --root .                                 # فحص حدود المعمارية المعرّفة
code-atlas scan --root . --since origin/main              # تحليل تغييرات Git منذ مرجع
code-atlas scan --root . --since origin/main --pr-summary atlas-pr.md
```

يتطلب `--since` مستودع Git وGit ومرجعًا أساسيًا متاحًا محليًا. اجلب الفرع الأساسي أولًا عند الحاجة، مثل `git fetch origin main`؛ وقد لا يتضمن النسخ السطحي تاريخًا كافيًا. للاستكشاف العام استخدم `scan` و`render` دون `--since`.

### الملفات الناتجة وGit

- `.code-atlas/.gitignore` — ينشأ عند عدم وجوده ويتجاهل محليًا محتويات مجلد البيانات الناتج.
- `.code-atlas/graph.json` — خريطة الاعتماد التدريجية وسجل عمليات المسح.
- `.code-atlas/delta-pending.json` — ملخص التغيير الأخير والأثر المحسوب مسبقًا.
- `.code-atlas/atlas.html` و`CODE_ATLAS.html` في جذر المستودع — اللوحة التفاعلية دون إنترنت.
- `CODE_ATLAS.md` — تقرير تعريفي مع Mermaid وروابط للملفات والرموز المكتشفة.

تخص الخريطة والتقارير المستودع المحدد عبر `--root`، لا الطلب الواحد. يحدّث `scan` ملف `.code-atlas/graph.json` تدريجيًا ويستبدل `.code-atlas/delta-pending.json` بفرق المسح الأخير. يحتفظ بما يصل إلى 20 مجموعة تغييرات مسجلة؛ ولا تضيف عمليات المسح التي لا تسجل تغييرًا ملفًا إلى السجل. هذا ليس سجل Git. يعيد `render` كتابة ملفات التقرير القياسية `CODE_ATLAS.md` و`CODE_ATLAS.html` و`.code-atlas/atlas.html` بدل إنشاء لوحة جديدة لكل طلب. لا يشغّل الوكيل Code Atlas مع كل رسالة؛ بل عند ملاءمة المهمة ودعم المضيف. يمكن للطلبات اللاحقة استخدام الخريطة نفسها إذا عملت على نسخة المستودع نفسها، لكن ذلك منفصل عن ذاكرة محادثة مزود الوكيل.

إذا لم يكن `.code-atlas/.gitignore` موجودًا، ينشئه Code Atlas ويضع فيه `*` لتجاهل البيانات داخل ذلك المجلد؛ ويترك أي ملف تجاهل موجود دون تغيير. لا يضيف الأداة قواعد إلى `.gitignore` في جذر مستودعك. لا يُتجاهل `CODE_ATLAS.html` و`CODE_ATLAS.md` تلقائيًا؛ إذا كنت لا تريد تتبعهما، أضف التالي إلى `.gitignore` في جذر المشروع (واحذف سطر أي تقرير تريد الاحتفاظ به في Git):

```gitignore
/CODE_ATLAS.html
/CODE_ATLAS.md
```

## أوامر التحليل الأخرى

- **الأثر:** `code-atlas impact path/to/file.ts --root .` يعرض الملفات التي تعتمد على الملف المستهدف بحسب المسافة، وملفات الاختبار التي يصلها مسار اعتماد. يحد `--depth N` نطاق البحث، ويُخرج `--json` بيانات قابلة للمعالجة.
- **سياق الوكيل:** `code-atlas slice path/to/file.ts --root .` يعرض سياقًا مركزًا قبل تعديل الملف.
- **حدود المعمارية:** أضف `code-atlas.boundaries.json` إلى جذر المستودع ثم نفّذ `code-atlas check --root .`. راجع [`boundaries.md`](skills/code-atlas/references/boundaries.md). ويمكن للإجراء فرض هذه القواعد عبر `check_boundaries: true`.
- **التغييرات:** يقارن `scan --since origin/main` نطاقًا في Git، ويكتب الخيار `--pr-summary PATH` تقرير أثر Markdown إضافيًا.

## GitHub Actions لطلبات الدمج

لديك [ملف سير عمل كامل وجاهز](skills/code-atlas/references/ci-pr-workflow.yml)؛ انسخه إلى `.github/workflows/code-atlas.yml`. يتضمن `on` و`jobs` والصلاحيات وcheckout للتاريخ كاملًا وسلوك طلبات الدمج من النسخ المتفرعة. لا تلصق خطوات المثال في جذر الملف؛ يجب وضعها داخل job. يمنح النموذج `contents: read` و`pull-requests: write` ويستخدم الإجراء `mohamad-tn/code-atlas@v1`.

يكتب الإجراء ملخصًا ضمن الوظيفة دائمًا، لكنه يكتب أو يحدّث تعليقًا على طلب الدمج فقط إذا كان الفرع من المستودع نفسه. طلبات الدمج من النسخ المتفرعة تحصل على الملخص بلا تعليق. درجة المخاطر موضحة بالصيغة `reach + churn + untested` من 0 إلى 100، ولا تمثل نسبة تغطية اختبارات؛ راجع [`risk-score.md`](skills/code-atlas/references/risk-score.md).

## خطاف ما بعد الإيداع الاختياري

الخطاف الاختياري سكربت Bash. ثبّته من Linux/macOS أو Git Bash على Windows:

```bash
bash "/path/to/code-atlas/skills/code-atlas/scripts/install_hooks.sh"
```

يحدّث الخريطة بعد الإيداعات ويحافظ على محتوى الخطاف الموجود، وهو قابل للتكرار ويدعم Git worktrees و`core.hooksPath`. أضف `--uninstall` لإزالة الكتلة التي يديرها وحده. يتطلب Git وBash؛ أما مشغّلا CMD وPowerShell فيشغّلان CLI ولا يثبتان الخطاف.

## اللغات والأطر وحدود التحليل

يمسح المحلل ملفات `.py` و`.ts` و`.tsx` و`.mts` و`.cts` و`.js` و`.jsx` و`.mjs` و`.cjs` و`.cs` و`.go` و`.proto` حتى 1 ميغابايت. يكتشف أنواعًا محددة من العلاقات: استيرادات JS/TS ومسارات `tsconfig.json` أو `jsconfig.json` الجذرية، واستيرادات Python المحلية، وحزم Go ضمن `go.mod` الجذري، واستيرادات Protobuf، ومراجع أسماء أنواع C#، وروابط أحداث مستخرجة بأنماط نصية.

تسميات Next.js وAngular وReact وخوادم Node وASP.NET وABP تقديرية وتعتمد على الاستيراد أو أنماط النص، وليست تحليلًا دلاليًا للمشروع كله. هذه أداة خرائط ساكنة قائمة على الأنماط، وليست compiler أو language server أو متتبع تشغيل أو أداة قياس تغطية. قد لا تكتشف الاستيراد الديناميكي أو الانعكاس أو حقن الاعتماديات النصي أو الكود المولّد أو إعدادات المسارات المتداخلة أو أنماطًا كثيرة من مساحات العمل والحزم. لا تحلل Java أو Rust أو Ruby أو اللغات غير المدرجة. تعامل مع العلاقات والتنبيهات بوصفها مؤشرات تستحق التحقق من المصدر؛ و«لم يُكتشف» لا تعني أن العلاقة غير موجودة. راجع [`framework-adapters.md`](skills/code-atlas/references/framework-adapters.md).

داخل Git، يعتمد اختيار الملفات على الملفات المتتبعة والملفات غير المتجاهلة ويطبق قواعد Git. خارج مستودع Git (أو عند تعذر سرد Git للملفات)، يستخدم جولة ملفات ولا يطبق قواعد `.gitignore`؛ لكنه يتجاوز مجلدات البناء/الموردين المعروفة والروابط الرمزية والملفات الأكبر من 1 ميغابايت في الحالتين. لا يتوفر `--since` إلا داخل مستودع Git ومع وجود المرجع المطلوب.

## الخصوصية والأمان

يجري المسح وإنشاء التقارير محليًا بلا تتبع أو اتصالات شبكة، ولا يشغّل المحلل كود المشروع. تحفظ الخريطة بيانات وصفية مشتقة من المستودع: مسارات الملفات وأحجامها وبصماتها، وأسماء الرموز المكتشفة وأرقام الأسطر ومسارات/أسماء الاستيراد ومعلومات فضاء الأسماء والأنواع وتسميات الاختبارات والتنبيهات التقديرية وأسماء الأحداث (وقد تكون أسماء الأحداث مقتبسة من نصوص ثابتة في المصدر). وفي C# تحفظ أيضًا كلمات/معرّفات مستخرجة من الملف كاملًا لمطابقة مراجع الأنواع التقريبية؛ وقد تشمل كلمات من التعليقات أو النصوص الثابتة. وقد تحتوي `notes.en` و`notes.ar` الاختيارية نصًا يكتبه المستخدم. لا تحفظ الأداة ملفات المصدر كاملة أو أسطرها كاملة. قد تبقى البيانات الوصفية والملاحظات حساسة؛ راجع ملفات الخريطة والتقارير قبل مشاركتها. تحفظ اللوحة التفاعلية اللغة والدور وطريقة عرض الخريطة ومرشحات العلاقات وحالة اللوحات وأنماط عرض الأقسام فقط في `localStorage` بالمتصفح؛ ولا تحفظ استعلام البحث أو الملف المحدد. ولا يمنع تعذر التخزين المحلي تشغيل اللوحة.

تنزيل الأداة وتثبيتها وتشغيل GitHub Action وطلب تحليل وكيل ذكاء اصطناعي لمحتوى المستودع لها سلوك شبكي وسياسات منفصلة. يستخدم GitHub Action واجهات GitHub لنشر تعليق طلب الدمج عند السماح بذلك، وقد يرسل الوكيل سياقًا وفق سياسة مزوده. اللوحة مستقلة ولا تحمّل موارد خارجية. راجع [SECURITY.md](SECURITY.md)؛ إصلاحات الأمان تُقدّم للإصدار الأحدث فقط.

## المساهمة

نرحب بالبلاغات وطلبات الدمج. اقرأ [CONTRIBUTING.md](CONTRIBUTING.md)، ثم شغّل `python3 -m unittest discover -s tests -v`. مشروع مرتبط: [engineering-rules](https://github.com/mohamad-tn/engineering-rules)، بوابات دمج حقيقية للكود الذي يكتبه الذكاء الاصطناعي.

الرخصة MIT © Mohamad Tonbary

</div>
