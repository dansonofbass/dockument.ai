> نسخه V3: استنتاج زبانی اکنون آنلاین است. مطالب مدل محلی در این یادداشت‌ها صرفاً تاریخی هستند. راهنمای جاری: [مدل‌های آنلاین](online-models.md)، [پنل مدیر](admin-panel.md)، [ارزیابی](benchmarking.md).

# مرز امنیتی دقیق

## مسئله و انتخاب

مرز پشتیبانی‌شده یک کاربر مورداعتماد روی localhost است. امضای PDF، حجم ۲۰ MiB، ۱۰۰ صفحه، رد رمزگذاری، نام مسیر UUID، کنترل origin و token اختیاری داریم. این‌ها معادل sandbox فایل مخرب یا جداسازی سازمان‌ها نیستند.

## رفتار داخلی و جایگزین‌ها

parser در subprocess با سقف ۱۲۰ ثانیه اجرا می‌شود؛ بودجه داخلی Docling برابر ۱۱۰ ثانیه و job پانزده دقیقه است. محدودیت حافظه OS نداریم و کتابخانه بومی PDF هنوز سطح حمله دارد. متن سند داده غیرقابل‌اعتماد است؛ مدل ابزار اجرایی ندارد.

## کد، آزمون و توضیح مصاحبه

scripts/secret_check.py و Gitleaks منبع و تاریخچه را کنترل کردند و leak پیدا نشد. scanner تضمین مطلق نیست. تست malformed PDF، auth/origin، evidence ساختگی و CSV formula اجرا می‌شود. کد در main.py، parsing.py، storage.py و tests است.

## محدودیت و رشد

Ollama یا API خصوصی را عمومی نکنید. برای رشد به tenant auth، محدودیت resource سیستم‌عامل، backup، retention و audit دسترسی نیاز است. مجوز CUAD annotation با حقوق قرارداد جداست؛ weights و data و .env در Git نیستند.

فهرست دو زبان در docs/INDEX.md و وضعیت واقعی در docs/PROJECT_STATUS.md است.
