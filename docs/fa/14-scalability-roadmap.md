> نسخه V3: استنتاج زبانی اکنون آنلاین است. مطالب مدل محلی در این یادداشت‌ها صرفاً تاریخی هستند. راهنمای جاری: [مدل‌های آنلاین](online-models.md)، [پنل مدیر](admin-panel.md)، [ارزیابی](benchmarking.md).

# رشد بر اساس اندازه‌گیری

## مسئله و انتخاب

روی یک دستگاه محدود، افزایش concurrency می‌تواند به جای سرعت، swap و timeout ایجاد کند. هنگام بررسی، RAM به ۹۶ درصد و فضای دیسک آزاد به حدود ۱٫۷۱ GiB رسید. ابتدا RAM/CPU/صف و خطا را اندازه بگیرید.

## رفتار داخلی و جایگزین‌ها

صف PostgreSQL با lease و fencing چند worker را پشتیبانی می‌کند، ولی فایل محلی برای چند host مناسب نیست. جداسازی worker OCR و inference، semaphore ظرفیت مدل و object storage قدم‌های بعدی‌اند. صف‌گذاری تنها به معنی exactly-once اثر خارجی نیست.

## کد، آزمون و توضیح مصاحبه

نقطه شروع docs/SCALABILITY.md، db.py و workers.py است. recovery واقعی از چهار claimant فقط یک lease جایگزین ساخت. این تست correctness بود نه benchmark throughput. داده‌ای برای p95 یا یک میلیون سند نداریم.

## محدودیت و رشد

Phase 2 فقط پس از تکمیل و review فاز اول: schema کلید/مقدار/رابطه، metric هندسی و رابطه‌ای، داده مجاز و UI فرم لازم دارد. ingestion/OCR/canonical/storage/worker/review قابل استفاده مجدد است؛ FUNSD هنوز دانلود نشده است.

فهرست دو زبان در docs/INDEX.md و وضعیت واقعی در docs/PROJECT_STATUS.md است.
