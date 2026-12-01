# گالنی — نسخه استاتیک (GitHub Pages)

بازسازی استاتیک کامل galleny.com — بدون وردپرس، بدون فروش؛ همه دوره‌ها رایگان.

## ساختار
- `site/` — پروژه Astro (قالب، صفحات، دیتا)
- `site/src/data/site-data.json` — کل محتوا (دوره‌ها، بلاگ، دسته‌ها)
- `site/src/lib/faqs.ts` — متن سوالات متداول
- `site/public/assets/` — تصاویر (تامب‌نیل‌ها، محتوا، برند)
- `data/` — خروجی خام استخراج از wp-json (مرجع)

## ویرایش محتوا
- **لینک یوتیوب یک دوره:** در `site/src/data/site-data.json` فیلد `videoUrl` دوره موردنظر رو پر کن و rebuild کن.
- **متن‌های ثابت:** در فایل‌های `site/src/pages/*.astro`

## ران لوکال
```bash
cd site
npm install     # فقط بار اول
npm run dev     # توسعه با هات‌ریلود → localhost:4321
npm run build   # بیلد نهایی در site/dist
npm run preview # پیش‌نمایش بیلد شده
```

## دیپلوی
پوش به `main` → GitHub Action خودکار بیلد و منتشر می‌کنه (`.github/workflows/deploy.yml`).
در تنظیمات ریپو: **Settings → Pages → Source: GitHub Actions**.
دامنه galleny.com بعداً با CNAME وصل میشه.
