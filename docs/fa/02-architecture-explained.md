> نسخه V3: استنتاج زبانی اکنون آنلاین است. مطالب مدل محلی در این یادداشت‌ها صرفاً تاریخی هستند. راهنمای جاری: [مدل‌های آنلاین](online-models.md)، [پنل مدیر](admin-panel.md)، [ارزیابی](benchmarking.md).

# معماری یکپارچه با مرزهای روشن

## مسئله و انتخاب

modular monolith یعنی یک پروژه با ماژول‌های مستقل برای HTTP، parsing، retrieval، extraction، storage و worker. به جای چند سرویس پیچیده، مسئولیت‌ها در کد جدا هستند. API سریع job می‌سازد و worker پردازش سنگین را اجرا می‌کند.

## رفتار داخلی و جایگزین‌ها

FastAPI با Pydantic شکل داده و OpenAPI را می‌سازد. SQLAlchemy و Alembic persistence و migration را مدیریت می‌کنند. PostgreSQL مسیر مشترک اصلی و SQLite مسیر ساده توسعه است. Next.js/React رابط را می‌سازند و PDF.js صفحه اصلی را به pixel تبدیل می‌کند. Ollama فقط از worker فراخوانی می‌شود.

## کد، آزمون و توضیح مصاحبه

مسیر خواندن: schemas.py→parsing.py→retrieval.py→extraction.py→workers.py→main.py. آزمون HTTP و worker و PostgreSQL واقعی انجام شده؛ در Docker هم upload تا export موفق بود. microservice قبل از مشاهده bottleneck، هزینه شبکه و عملیات می‌آورد.

## محدودیت و رشد

برای چند کاربر باید مرز tenant و authorization واقعی اضافه شود. برای چند میزبان فایل محلی کافی نیست. ابتدا object storage و worker poolهای محدود، سپس در صورت شواهد contention جدا کردن سرویس‌ها منطقی است.

فهرست دو زبان در docs/INDEX.md و وضعیت واقعی در docs/PROJECT_STATUS.md است.
