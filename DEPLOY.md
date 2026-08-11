# PharmIntel AI — راهنمای دیپلوی کامل روی Railway

این راهنما به شما کمک می‌کند کل پروژه (Backend + Frontend + PostgreSQL + Redis) را در کمتر از ۲۰ دقیقه روی Railway بالا بیاورید.

---

## پیش‌نیازها

1. حساب GitHub
2. حساب Railway → https://railway.app (با GitHub لاگین کنید)
3. (اختیاری ولی توصیه‌شده) کلید OpenAI یا هر LLM سازگار

---

## مرحله ۱: پروژه را روی GitHub بگذارید

1. یک ریپازیتوری جدید خالی روی GitHub بسازید (مثلاً `pharmintel`)
2. همه فایل‌های این پوشه را داخل آن آپلود کنید (یا با git push کنید)

```bash
git init
git add .
git commit -m "Initial commit - PharmIntel AI"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/pharmintel.git
git push -u origin main
```

---

## مرحله ۲: پروژه جدید در Railway بسازید

1. به https://railway.app بروید و لاگین کنید
2. روی **New Project** کلیک کنید
3. گزینه **Deploy from GitHub repo** را انتخاب کنید
4. ریپازیتوری `pharmintel` را انتخاب کنید

---

## مرحله ۳: سرویس‌ها را اضافه کنید

### ۳.۱ دیتابیس PostgreSQL
- روی پروژه کلیک کنید → **+ New** → **Database** → **Add PostgreSQL**
- Railway خودش متغیرهای `DATABASE_URL` و ... را می‌سازد

### ۳.۲ Redis
- **+ New** → **Database** → **Add Redis**

### ۳.۳ Backend
- **+ New** → **GitHub Repo** (همان ریپو) 
- Root Directory را روی `backend` بگذارید
- یا اگر از Dockerfile ریشه استفاده می‌کنید، Build را روی `backend/Dockerfile` تنظیم کنید

**بهتر است:**
- Service Name: `backend`
- Dockerfile Path: `backend/Dockerfile`
- Root Directory: `/` (یا خالی)

### ۳.۴ Frontend
- **+ New** → همان ریپو
- Service Name: `frontend`
- Dockerfile Path: `frontend/Dockerfile`

---

## مرحله ۴: متغیرهای محیطی (Variables)

### برای سرویس **backend**:

این‌ها را اضافه کنید (مقادیر را با اطلاعات واقعی خودتان جایگزین کنید):

```
DATABASE_URL=${{Postgres.DATABASE_URL}}
REDIS_URL=${{Redis.REDIS_URL}}
NCBI_EMAIL=your-email@example.com
NCBI_API_KEY=
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
JWT_SECRET=یک-رشته-بلند-تصادفی-حداقل-۳۲-کاراکتر
POLL_INTERVAL_MINUTES=15
MIN_CREDIBILITY_SCORE=35
```

> نکته: Railway برای Postgres و Redis متغیرهای داخلی دارد. از دکمه **Variable Reference** استفاده کنید تا `DATABASE_URL` و `REDIS_URL` را به درستی وصل کنید.

### برای سرویس **frontend**:

بعد از اینکه Backend دیپلوی شد و دامنه عمومی گرفت:

```
NEXT_PUBLIC_API_URL=https://backend-xxxx.up.railway.app
```

(آدرس دقیق Backend را از تب Settings → Domains کپی کنید)

---

## مرحله ۵: دامنه عمومی (Public Domain)

برای هر دو سرویس Backend و Frontend:

1. به سرویس بروید → **Settings** → **Networking** / **Domains**
2. روی **Generate Domain** کلیک کنید

- دامنه Frontend را به عنوان لینک اصلی سایت استفاده کنید
- دامنه Backend را در `NEXT_PUBLIC_API_URL` فرانت قرار دهید

---

## مرحله ۶: اولین جمع‌آوری مقالات

بعد از بالا آمدن سرویس‌ها، یک بار دستی جاب را اجرا کنید:

```bash
curl -X POST https://YOUR-BACKEND-URL/api/v1/jobs/collect
```

یا از داخل Railway → Backend → Shell همین دستور را بزنید.

---

## نکات مهم

- بدون `LLM_API_KEY` هم سایت کار می‌کند (از fallback analyzer استفاده می‌شود)
- نوتیفیکیشن ایمیل و تلگرام اختیاری هستند
- برای امنیت بیشتر بعداً `allow_origins` را در CORS محدود کنید
- اگر خطای CORS دیدید، مطمئن شوید Backend دوباره دیپلوی شده و CORS اضافه شده باشد

---

## لینک‌های مفید بعد از دیپلوی

- سایت اصلی: `https://frontend-xxxx.up.railway.app`
- API Docs (Swagger): `https://backend-xxxx.up.railway.app/docs`
- Health check: `https://backend-xxxx.up.railway.app/health`

---

موفق باشید!  
اگر در هر مرحله‌ای گیر کردید، اسکرین‌شات یا متن خطا را بفرستید تا راهنمایی کنم.
