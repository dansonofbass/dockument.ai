> نسخه V3: استنتاج زبانی اکنون آنلاین است. مطالب مدل محلی در این یادداشت‌ها صرفاً تاریخی هستند. راهنمای جاری: [مدل‌های آنلاین](online-models.md)، [پنل مدیر](admin-panel.md)، [ارزیابی](benchmarking.md).

# CUAD و جلوگیری از نشت برچسب

## چیست و چرا لازم است؟

CUAD شامل ۵۱۰ قرارداد و ۴۱ دسته مرور حقوقی است. ۴۰۸ قرارداد train و ۱۰۲ test رسمی را دست‌نخورده نگه داشتیم. validation با hash عنوان فقط از train ساخته می‌شود.

## داخل برنامه چگونه کار می‌کند؟

آرشیو annotation و commit منبع pin شده‌اند. ۵۱۰ PDF اصلی با hash بررسی و ۵۱۰ عنوان به PDF وصل شدند. یک نام Harpoon alias صریح لازم داشت. یک جفت متن تکراری فقط داخل train است و از مرز split عبور نمی‌کند.

## انتخاب، جایگزین و محدودیت

دانلود PDF با داشتن متن annotation یکی نیست. تطبیق نام و پوشش واژه‌ها کنترل اتصال است، نه اثبات برابری دقیق همه offsetهای PDF با متن annotation. اسناد اصلی در Git قرار ندارند.

## مسیر کد

datasets/scripts/acquire_pdfs.py، align_pdfs.py، datasets/adapters/cuad.py، data/manifests/cuad-alignment.json

## آزمون و بازتولید

manifest را بررسی کنید: missing و ambiguous باید صفر باشند. در evaluation پاسخ‌های gold فقط بعد از ذخیره prediction به scorer داده می‌شوند.

## مصاحبه و رشد سامانه

اگر test را وارد prompt یا retrieval کنید نتیجه خوش‌بینانه و نامعتبر می‌شود. مجوز annotation را از حقوق متن قرارداد جدا کنید. FUNSD فعلاً ایزوله، غیرفعال و دانلودنشده است.

وضعیت نهایی را در `docs/PROJECT_STATUS.md` و عددهای خام را در `reports/` ببینید. Phase 2 و FUNSD هنوز غیرفعال‌اند.
