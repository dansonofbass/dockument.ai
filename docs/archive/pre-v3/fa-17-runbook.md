# راهنمای عیب‌یابی اجرای محلی

## چیست و چرا لازم است؟

ابتدا API و PostgreSQL و سپس worker را بررسی کنید. queued ماندن معمولاً یعنی worker بالا نیست. completed بدون نتیجه قابل قبول ممکن است unsupported یا validation_failed دسته‌ها باشد؛ وضعیت را پنهان نکنید.

## داخل برنامه چگونه کار می‌کند؟

برای native نمونه baseline را اجرا کنید. برای OCR، Docling، مدل‌های محلی و Tesseract لازم‌اند. برای Ollama، /api/tags و نام دقیق مدل را کنترل کنید. برنامه fallback پولی ندارد.

## انتخاب، جایگزین و محدودیت

افزایش timeout همیشه راه‌حل نیست: اسکن می‌تواند RAM و CPU را اشغال کند. budget داخلی ۱۱۰ ثانیه، subprocess ۱۲۰ ثانیه و job پانزده دقیقه است. محدودیت حافظه OS هنوز پیاده نشده است.

## مسیر کد

README.md، docs/QUICKSTART.md، docs/TESTING.md، scripts/verify_postgres_recovery.py

## آزمون و بازتولید

RUN_LAYOUT=1 و RUN_LOCAL_MODEL=1 تست واقعی را فعال می‌کنند. تست database مخرب است؛ پایگاه جدا لازم دارد. برای browser RUN_LAYOUT_E2E=1، API/worker واقعی و portهای 8000/3000 را آماده کنید.

## مصاحبه و رشد سامانه

ابتدا symptom، سپس evidence و بعد اصلاح قابل تکرار را بگویید: خطای volume، JSON ناتمام، RapidOCR timeout و جدول غیرقابل scroll با کیبورد نمونه‌های واقعی این پروژه‌اند.

وضعیت نهایی را در `docs/PROJECT_STATUS.md` و عددهای خام را در `reports/` ببینید. Phase 2 و FUNSD هنوز غیرفعال‌اند.
