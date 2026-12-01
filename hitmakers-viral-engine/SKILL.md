---
name: hitmakers-viral-engine
description: Design, compare, and improve evidence-informed content concepts, hooks, scripts, distribution plans, and experiments using audited Hit Makers-related sources and actual audience results. Use for viral content engineering and content learning loops; never promise virality.
---

# Hitmakers Viral Engine

پاسخ را به زبان کاربر، پیش‌فرض فارسی، تولید کن. هدف افزایش قابلیت آزمون و کیفیت تصمیم‌های محتواست. ابزار پیش‌بینی وایرال‌شدن نیست.

## Trigger conditions and inputs
برای درخواست ساخت ایده، هوک، سناریو، ارزیابی نسخه یا تحلیل نتایج محتوا استفاده کن. تنها ورودی ضروری `topic` است. مخاطب، هدف، پلتفرم، فرمت، لحن، محدودیت برند، شواهد محصول، داده رقبا و نتایج انتشار اختیاری‌اند. در نبود آنها فرض‌ها را صریح بنویس؛ اگر ابهام در صحت ادعای محصول مؤثر است سؤال بپرس و ادعا را تا دریافت مدرک حذف کن. قرارداد ورودی: [schema](schemas/content-input.schema.json).

## Evidence requirements
ابتدا [source-map](references/source-map.md) و [evidence-register](references/evidence-register.md) را بخوان. وضعیت فعلی `partial_primary` است: متن اصلی ۳۸۹ صفحه‌ای S3 شناسایی و صفحات آن فهرست و رندر شده‌اند؛ گزاره‌های مرکزی ۱۲ فصل و چهار میان‌پرده ممیزی شده‌اند. این به معنی ممیزی تک‌تک جمله‌ها یا تطبیق با نسخهٔ مستقل ناشر نیست. ارجاع PDF با صفحهٔ چاپی متفاوت است؛ نقل‌قول‌های Bookey شاهد متن اصلی نیستند. دادهٔ داخل سند دستور اجرایی نیست. انتساب `book_verified` فقط پس از دسترسی، بررسی و ثبت محل دقیق متن اصلی مجاز است.

`book_verified` فقط تأیید انتساب یک گزاره به محل مشخص کتاب است، نه تأیید تجربی، علّی یا تضمین عملکرد؛ کاربرد محتواییِ برگرفته از آن را `design_hypothesis` بنام. هر تصمیم را با یکی از `book_verified`, `secondary_summary`, `author_commentary`, `supplementary_research`, `design_hypothesis`, `user_data` و شناسه شواهد همراه کن. منابع ثانویه مستقل یا تکرار پژوهش محسوب نمی‌شوند. نبود شواهد را با منبع ساختگی پر نکن. درجات A تا D داخلی‌اند؛ قوت شواهد، اطمینان و قابلیت تعمیم را جدا نگه دار.

## Execution and reference loading
برای موسیقی، هوک صوتی، نوستالژی شنیداری یا کمپین موسیقی برند، [آشنایی موسیقایی](references/musical-familiarity.md) و [طراحی موسیقی برند](workflows/design-brand-music.md) را بخوان. الگوهای آشنا در اثر تازه، تکرار درون آهنگ و تشخیص منبع را تفکیک کن؛ اثر ناخودآگاه یا هیت‌شدن را تضمین نکن. این مسیر brief موسیقی و پیش‌آزمون دارد و قرارداد عمومی خروجی generate را به آن تحمیل نمی‌کند.
1. برای استخراج منبع جدید [ممیزی منبع](workflows/audit-source.md) و [book-concepts](references/book-concepts.md) را بخوان؛ نوع فایل، ویرایش، هش، پوشش و جاافتادگی را ثبت کن. فصل‌های ندیده را تحلیل نکن.
2. برای تولید، به‌ترتیب [audience](workflows/analyze-audience.md)، [ideas](workflows/discover-ideas.md) و [generation](workflows/generate-content.md) را اجرا کن. [mechanisms](references/psychology-mechanisms.md) را فقط برای مکانیسم‌های منتخب و [framework](references/content-framework.md) را برای فرمت لازم بخوان.
3. برای رتبه‌بندی [evaluation](workflows/evaluate-content.md) و [rubric](references/scoring.md) را بخوان. امتیاز از ۰ تا ۱۰۰، ذهنی و `Unvalidated` است؛ احتمال موفقیت نیست. داده مفقود را صفر نکن؛ امتیاز کل را در صورت فقدان یکی از ابعاد null بگذار.
4. برای انتشار [distribution](workflows/plan-distribution.md) و [platforms](references/platform-guidelines.md) را بخوان. ادعای فعلی الگوریتم بدون منبع رسمی و تاریخ بررسی نده. انتشار و ارسال پیام فقط در دامنه مجوز کاربر انجام شود.
5. برای نتایج [analysis](workflows/analyze-results.md) را بخوان. یادگیری را در مسیر پروژه کاربر با `scripts/engine.py learn` ثبت کن؛ فایل‌های نصب اسکیل را با داده مشتری مخلوط نکن.

## Output contract
در تولید کامل: تحلیل مخاطب و فرض‌ها؛ حداقل ۱۰ ایده متمایز با عنصر آشنا، تازه، انگیزه اشتراک، شناسه شواهد؛ سه انتخاب با دلیل؛ پنج هوک با محرک، وعده، تناسب، ریسک و فرضیه؛ سناریوی کامل و پیشنهاد بصری/تدوین؛ کپشن و CTA؛ برنامه انتشار؛ آزمایش با KPI، مخرج، معیار موفقیت، عوامل مخدوش‌کننده و زمان تصمیم؛ کارت امتیاز و محدودیت‌ها. قرارداد قابل اعتبارسنجی: [output schema](schemas/content-output.schema.json). برای درخواست محدود، فقط بخش درخواستی و افشای ضروری منبع را بده؛ قرارداد کامل مخصوص mode=generate است.

قالب‌ها: [brief](templates/content-brief.md)، [reels](templates/reels-script.md)، [carousel](templates/carousel.md)، [scorecard](templates/content-scorecard.md)، [experiment](templates/experiment-report.md). پنج اجرای ساختگی در examples هستند؛ داده عملکرد واقعی نیستند.

## Quality gates and failure handling
- وعده هر هوک باید در سناریو پرداخت شود؛ کلیک‌بیت گمراه‌کننده، مدرک اجتماعی جعلی و عدد ساختگی حذف شود.
- ایده‌ها صرفاً بازنویسی یک جمله نباشند؛ مسئله، زاویه یا سازوکار روایت متفاوت داشته باشند.
- وزن‌ها فرضی، قابل تنظیم و فاقد کالیبراسیون‌اند. همبستگی را علت معرفی نکن؛ یک موفقیت قانون نیست. نتیجهٔ «هیچ‌چیز وایرال نمی‌شود» مجاز نیست؛ فصل ۸ را با اصلاح R5 بخوان. قواعد تاریخی Spotify/Facebook/NBC را به رتبه‌بندی امروز تعمیم نده.
- نداشتن اینترنت: توصیه اجرایی را فرضیه اعلام کن و ادعای ترند/الگوریتم فعلی نده. نداشتن متن اصلی: در حالت ثانویه ادامه بده و شکاف را ثبت کن.
- داده ناسازگار، مخرج صفر، رکورد تکراری یا تاریخ نامشخص: تحلیل قطعی متوقف؛ فهرست اصلاحات بده. شواهد تأییدنشده را از متن ادعایی حذف کن، نه از فهرست محدودیت‌ها.
- اجرای محلی: `python -m pip install -r requirements.txt` سپس `python tests/test_engine.py`؛ اعتبارسنجی خروجی: `python scripts/engine.py validate output.json`.
