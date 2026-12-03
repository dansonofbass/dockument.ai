> نسخه V3: استنتاج زبانی اکنون آنلاین است. مطالب مدل محلی در این یادداشت‌ها صرفاً تاریخی هستند. راهنمای جاری: [مدل‌های آنلاین](online-models.md)، [پنل مدیر](admin-panel.md)، [ارزیابی](benchmarking.md).

# PostgreSQL و worker بادوام

## چیست و چرا لازم است؟

PostgreSQL داده و صف job را پایدار نگه می‌دارد. worker پردازش را جدا از API انجام می‌دهد. SQLite برای توسعه تک‌کاربره ساده‌تر است؛ PostgreSQL مسیر اصلی چند worker است.

## داخل برنامه چگونه کار می‌کند؟

claim با compare-and-set و lease دارای UUID انجام می‌شود. heartbeat زنده بودن را ثبت می‌کند. worker قدیمی با token منقضی نمی‌تواند نتیجه ثبت کند. نتیجه و completed در یک transaction می‌آیند. review به تاریخچه اضافه می‌شود.

## انتخاب، جایگزین و محدودیت

Redis/Celery سرویس اضافه می‌خواهد؛ قبل از مشاهده contention لازم نیست. JSON برای صفحه و evidence توسعه را ساده می‌کند ولی query SQL جزئی را محدود می‌کند. فایل محلی برای چند میزبان کافی نیست.

## مسیر کد

apps/api/app/db.py، workers.py، scripts/verify_postgres_recovery.py

## آزمون و بازتولید

یک پردازش واقعی پس از claim با exit 7 کشته شد؛ lease عمداً پیر شد و فقط یکی از چهار claimant جایگزین شد. PostgreSQL 17.7، migration و مسیر container upload→review→export واقعاً اجرا شدند.

## مصاحبه و رشد سامانه

از fencing برای جلوگیری از ثبت دیرهنگام مثال بزنید. تست‌ها جدول‌ها را پاک می‌کنند؛ همیشه دیتابیس dockument_test جدا بسازید، هرگز پایگاه داده کاربر را ندهید.

وضعیت نهایی را در `docs/PROJECT_STATUS.md` و عددهای خام را در `reports/` ببینید. Phase 2 و FUNSD هنوز غیرفعال‌اند.
