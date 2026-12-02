# Docker و نمایش عمومی

## چیست و چرا لازم است؟

Docker وابستگی‌های سرویس را در image و compose کنار PostgreSQL، API، worker و frontend قرار می‌دهد. image اصلی عمداً مدل‌ها و Docling بزرگ را ندارد. OCR کامل در مسیر native تأیید شد؛ container پایه جداگانه تأیید شد.

## داخل برنامه چگونه کار می‌کند؟

compose با PostgreSQL 17.7 واقعاً بالا آمد. upload، ۴۱ نتیجه baseline، edit انسان و export اجرا شد. نخست مالکیت volume باعث خطای upload بود؛ ساخت پوشه و chown پیش از USER غیرroot آن را رفع کرد.

## انتخاب، جایگزین و محدودیت

قرار دادن API خصوصی روی اینترنت به احراز هویت و جداسازی tenant نیاز دارد. سایت عمومی فقط قرارداد synthetic ازپیش‌محاسبه‌شده دارد و upload و inference زنده ندارد. این دو deployment را یکی ندانید.

## مسیر کد

compose.yml، infrastructure/api.Dockerfile، apps/web/.openai/hosting.json، scripts/verify_compose.py

## آزمون و بازتولید

README دستور startup دارد. repo واقعی https://github.com/dansonofbass/dockument.ai و demo واقعی https://dockument-ai-contracts.elegantninja256.chatgpt.site است. نتیجه native انتشار در reports/site-publication.json ثبت می‌شود.

## مصاحبه و رشد سامانه

GitHub Actions اولیه سبز شد، ولی هر commit تازه باید CI خودش را پاس کند. حجم Docker، RAM، اسناد و وزن‌ها را از Git جدا نگه دارید.

وضعیت نهایی را در `docs/PROJECT_STATUS.md` و عددهای خام را در `reports/` ببینید. Phase 2 و FUNSD هنوز غیرفعال‌اند.
