> نسخه V3: استنتاج زبانی اکنون آنلاین است. مطالب مدل محلی در این یادداشت‌ها صرفاً تاریخی هستند. راهنمای جاری: [مدل‌های آنلاین](online-models.md)، [پنل مدیر](admin-panel.md)، [ارزیابی](benchmarking.md).

# خواندن کد با دنبال کردن یک سند

## مسئله و انتخاب

از apps/api/app/schemas.py شروع کنید: Document→Page→Block و Extraction→Value→Evidence. offset نویسه در متن همان صفحه است. سپس parsing.py را بخوانید که مسیر native یا Docling/Tesseract را انتخاب می‌کند.

## رفتار داخلی و جایگزین‌ها

retrieval.py passageهای محدود را انتخاب می‌کند. providers.py JSON محلی Qwen را می‌گیرد؛ extraction.py schema و شاهد را بررسی و normalization.py تاریخ روشن را عادی می‌کند. db.py و workers.py lease و transaction ثبت را هماهنگ می‌کنند.

## کد، آزمون و توضیح مصاحبه

main.py رابط HTTP و export و review است. frontend در documents/page.tsx، review.tsx و pdf-viewer.tsx مسیر کاربر را می‌سازد. یک نتیجه governing_law را از دکمه View page تا quote و offset و bbox واقعی دنبال کنید.

## محدودیت و رشد

برای آزمون README و TESTING.md را اجرا کنید. تست checkpoint از مدل جعلی برای ادعای دقت استفاده نمی‌کند؛ integration مدل واقعی جدا و opt-in است. برای تغییر هر ماژول، cache hash و ارزیابی saved configuration را کنترل کنید و سپس تست معنی‌دار همان مرز را اجرا کنید.

فهرست دو زبان در docs/INDEX.md و وضعیت واقعی در docs/PROJECT_STATUS.md است.
