# بازیابی قبل از استخراج

## چیست و چرا لازم است؟

chunking متن طولانی را به قطعه‌های محدود می‌شکند. retrieval قطعه‌های مرتبط با دسته را انتخاب می‌کند تا context مدل پر نشود. بازیابی پاسخ نهایی تولید نمی‌کند.

## داخل برنامه چگونه کار می‌کند؟

مسیر اصلی از مرز پاراگراف و رتبه‌بندی شبیه BM25 استفاده می‌کند. آزمایش جداگانه MiniLM ONNX محلی را برای semantic و hybrid با قطعه‌بندی fixed و structure مقایسه کرد.

## انتخاب، جایگزین و محدودیت

روی سه قرارداد validation، Recall@3 ساختاری+semantic برابر ۰٫۴۲۴۴ و ساختاری+keyword برابر ۰٫۳۵۴۳ بود. hybrid ساختاری ۰٫۳۶۴۱ شد؛ ترکیب همیشه بهتر نیست. این مطالعه کوچک دلیل تغییر پیش‌فرض نیست.

## مسیر کد

apps/api/app/retrieval.py، semantic.py، evaluation/scripts/retrieval_compare.py

## آزمون و بازتولید

reports/retrieval-comparison.json شامل Recall@3، precision@3، MRR و زمان query است. زمان query هزینه دانلود و ساخت index را شامل نمی‌شود.

## مصاحبه و رشد سامانه

شکست retrieval یعنی passage درست به مدل نرسیده؛ شکست extraction یعنی با وجود passage، پاسخ غلط شده است. برای مقیاس، index نسخه‌دار و ارزیابی دامنه گسترده لازم است.

وضعیت نهایی را در `docs/PROJECT_STATUS.md` و عددهای خام را در `reports/` ببینید. Phase 2 و FUNSD هنوز غیرفعال‌اند.
