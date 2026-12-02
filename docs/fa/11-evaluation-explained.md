# precision، recall و F1 با داده واقعی

## چیست و چرا لازم است؟

precision می‌پرسد از پاسخ‌های مثبت چندتا درست بودند؛ recall می‌پرسد از موارد واقعاً موجود چندتا پیدا شدند. F1 میانگین هارمونیک آن‌هاست و با یکی ضعیف، پایین می‌آید.

## داخل برنامه چگونه کار می‌کند؟

TP مثبت درست، FP مثبت اشتباه و FN مورد ازدست‌رفته است. scorer حضور بند را جدا از token F1 عبارت و exact match می‌سنجد. همه پاسخ‌های خالی می‌توانند exact کلی ظاهراً خوب بسازند؛ positive metric را جدا نشان می‌دهیم.

## انتخاب، جایگزین و محدودیت

baseline روی ۱۰۲ قرارداد test رسمی و ۴۱۸۲ سؤال، precision ۰٫۸۸۹۸، recall ۰٫۱۷۵۲ و F1 ۰٫۲۹۲۸ داشت: ۲۷ FP و ۱۰۲۶ FN. Qwen روی سه validation بود و مقایسه آن با کل test منصفانه نیست؛ profile یکسان انتخاب کنید.

## مسیر کد

evaluation/scripts/resumable.py، evaluation/scripts/run.py، docs/EVALUATION.md

## آزمون و بازتولید

checkpoint هر دسته atomic است. اجرا را تکرار کنید؛ دسته کامل سازگار نباید دوباره inference شود. تغییر schema/model/prompt باید cache را باطل کند. RUN_LAYOUT امتیاز CUAD را به OCR نسبت نمی‌دهد چون scoring از متن رسمی است.

## مصاحبه و رشد سامانه

scorer فعلی custom است نه scorer رسمی CUAD. exact مثبت مدل صفر و ۴۱ schema failure، موارد شکست واقعی‌اند. برای مقیاس resume و گزارش complete مهم‌تر از ادعای benchmark ناتمام است.

وضعیت نهایی را در `docs/PROJECT_STATUS.md` و عددهای خام را در `reports/` ببینید. Phase 2 و FUNSD هنوز غیرفعال‌اند.
