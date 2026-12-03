# متغیرهای محیطی

فایل .env ریشه تنها منبع محلی است و در Git ثبت نمی‌شود. نمونه .env.example کلید خالی دارد. ADMIN_PASSWORD_HASH و AUTH_SECRET محرمانه‌اند. APP_ENV=production و DEPLOYMENT_MODE=vercel و APP_BASE_URL با HTTPS و DATABASE_URL پایدار برای تولید لازم‌اند. AI_FREE_TIER_ONLY=true و AI_ALLOW_PAID_MODELS=false را حفظ کنید. کلیدها و رمزهای Production را به Preview نامطمئن ندهید. تغییر متغیر محیطی نیاز به استقرار دوباره دارد؛ تنظیمات مدل در پایگاه داده بدون استقرار تغییر می‌کند.

راهنمای کامل و جدول متغیرها: [English documentation](../INDEX.md).
