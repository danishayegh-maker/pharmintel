# PharmIntel AI — Pharmaceutical Literature Intelligence

سیستم هوشمند مانیتور و تحلیل مقالات دارویی و پزشکی.

- جمع‌آوری خودکار از PubMed + ClinicalTrials.gov + bioRxiv/medRxiv
- تحلیل با LLM (یا fallback)
- امتیازدهی اهمیت / شواهد / نوآوری / اعتبار ژورنال
- استخراج PICO و سطح شواهد Oxford CEBM
- نوتیفیکیشن داخل سایت + ایمیل + تلگرام
- سیستم عضویت و اشتراک شخصی‌سازی‌شده
- داشبورد Analytics

---

## اجرای محلی (با Docker)

```bash
cp .env.example .env
# کلیدهای لازم را در .env پر کنید (حداقل NCBI_EMAIL)

docker compose up --build
```

- فرانت‌اند: http://localhost:3000  
- بک‌اند + Swagger: http://localhost:8000/docs  
- جمع‌آوری دستی مقالات:  
  `curl -X POST http://localhost:8000/api/v1/jobs/collect`

---

## دیپلوی روی اینترنت

راهنمای کامل و قدم‌به‌قدم روی **Railway** را در فایل زیر ببینید:

👉 **[DEPLOY.md](./DEPLOY.md)**

---

## ساختار پروژه

```
pharmintel/
├── backend/          # FastAPI + SQLAlchemy + APScheduler
├── frontend/         # Next.js 15
├── docker-compose.yml
├── .env.example
└── DEPLOY.md         # راهنمای دیپلوی
```

---

این یک MVP است و سیستم تصمیم‌یار پزشکی معتبر محسوب نمی‌شود. خروجی‌های AI صرفاً جنبه اطلاع‌رسانی دارند.
