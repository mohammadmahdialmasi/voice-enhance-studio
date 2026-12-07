# استودیوی تقویت صدا ۱.۰.۰

استودیوی تقویت صدا یک برنامهٔ خصوصی‌محور و دوزبانه برای افزایش کیفیت گفتار در ویندوز است. با آن می‌توانید فایل صوتی را بارگذاری کنید، مدل در دسترس را انتخاب کنید، خروجی را پیش‌نمایش دهید و فایل WAV دریافت کنید.

**ویژگی‌های این انتشار**

- رابط فارسی و انگلیسی با چیدمان راست‌به‌چپ برای فارسی
- ورودی WAV، MP3، FLAC و OGG و خروجی همیشه WAV
- ادابتورهای مدل‌های محلی و نقاط انتهایی اختیاری Hugging Face
- سرور ویندوزی فقط روی حلقهٔ بازگشت به خود و بدون حساب کاربری
- نسخهٔ قابل‌حمل و نصب‌کنندهٔ بدون نیاز به دسترسی مدیر ویندوز
- بدون هویت‌های وزن مدل؛ وزن‌ها در بستهٔ اصلی گنجانده نشده‌اند

## نماهای برنامه

### رابط انگلیسی

![رابط استودیوی تقویت صدا به زبان انگلیسی](docs/screenshots/voice-enhance-en.png)

### رابط فارسی

![رابط استودیوی تقویت صدا به زبان فارسی و با چیدمان راست‌به‌چپ](docs/screenshots/voice-enhance-fa.png)

English guide: [README.md](README.md)

## نصب روی ویندوز ۶۴‌بیتی

یکی از دو نسخهٔ ویندوز را انتخاب کنید؛ هر دو برای اجرا به وزن مدل نیازی ندارند.

### نسخهٔ قابل‌حمل

1. فایل `VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0-Portable.exe` را دریافت کنید.
2. صحت آن را با `SHA256SUMS-v1.0.0.txt` بررسی کنید.
3. فایل را در پوشهٔ دلخواه قرار داده و اجرا کنید.

### نصب‌کننده

1. فایل `VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0-Setup.exe` را دریافت کنید.
2. صحت آن را با `SHA256SUMS-v1.0.0.txt` بررسی کنید.
3. نصب‌کننده را اجرا کنید. نصب برای هر کاربر در `%LOCALAPPDATA%\Programs\Voice Enhance Studio` انجام می‌شود و نیازی به دسترسی مدیر ندارد.

برنامه سرور را فقط روی `127.0.0.1` اجرا می‌کند، رابط داخلی را می‌گشاید و روی شبکهٔ LAN یا اینترنت گوش نمی‌دهد.

## استفاده

1. یک فایل صوتی پشتیبانی‌شده را بارگذاری کنید.
2. یک مدل در دسترس را انتخاب کنید.
3. نتیجهٔ تقویت‌شده را پیش‌نمایش کنید.
4. خروجی را به‌صورت WAV دریافت کنید.

حداکثر اندازهٔ ورودی ۳۲ مگابایت و حداکثر مدت آن ۱۰ دقیقه است. فقط صداهای تک‌کاناله یا دوکاناله و نرخ نمونه ۸ تا ۹۶ کیلوهرتز پذیرفته می‌شوند. فایل‌های MP3 با `miniaudio` و فایل‌های WAV، FLAC و OGG با `soundfile`/libsndfile خوانده می‌شوند.

دسترسی مدل‌ها هنگام اجرا بررسی می‌شود. برخی مدل‌های محلی به بسته‌های استنباط جداگانه و پشتیبانی سازگار PyTorch نیاز دارند. دانلود وزن‌ها بستهٔ اجرای آن مدل را نصب نمی‌کند. انتشار ویندوز عمداً کتابخانه‌های اختیاری استنباط و وزن مدل را حذف کرده است.

## فهرست مدل‌ها

| مدل | شیوهٔ اتصال | مجوز اصلی برای بررسی | توضیح |
|---|---|---|---|
| Inworld Voice Isolator | بستهٔ محلی اختیاری | Apache-2.0 | جداسازی صدای اصلی در داده‌های چندزبانه |
| Resemble Enhance | بستهٔ محلی اختیاری | MIT | آموزش با داده‌های انگلیسی؛ بدون درخواست زبان |
| SepFormer DNS-4 | بستهٔ اختیاری SpeechBrain | Apache-2.0 | انگلیسی، آلمانی، روسی، فرانسوی، ایتالیایی و اسپانیایی |
| SepFormer WHAM! | بستهٔ اختیاری SpeechBrain | Apache-2.0 | داده‌های آموزشی انگلیسی WHAM! |
| نقطهٔ انتهایی Hugging Face | نقطهٔ انتهایی امن اختیاری از راه دور | شرایط مدل و نقطهٔ انتهایی را بررسی کنید | فایل صوتی فقط پس از تنظیم و انتخاب ارسال می‌شود |

کیفیت و شرایط مجوز مدل‌ها متفاوت است. این برنامه عملکرد یکسان برای همهٔ زبان‌ها یا ضبط‌ها را تضمین نمی‌کند.

## حریم خصوصی

- فایل بارگذاری‌شده از طریق API حلقهٔ بازگشت به خود پردازش می‌شود و به‌عنوان کتابخانهٔ کاربر نگهداری یا به شخص ثالث ارسال نمی‌شود.
- فقط پس از تنظیم صریح و انتخاب مدل، صدای نرمال‌شدهٔ تک‌کاناله به نقطهٔ انتهایی Hugging Face ارسال می‌شود.
- نشانی نقطهٔ انتهایی و توکن‌ها تنظیمات محیطی مدیر هستند؛ کاربران نمی‌توانند نشانی دلخواه ارائه دهند.
- دادهٔ کش مدل در خارج از بستهٔ برنامه نگهداری می‌شود:
  - `%LOCALAPPDATA%\VoiceEnhanceStudio\cache\models`
  - یا پوشه‌ای که با `VOICE_ENHANCE_CACHE` تعیین شود
- فایل `.env`، توکن‌ها، وزن مدل‌ها یا فایل‌های خصوصی را در مخزن قرار ندهید.
- قبل از استفادهٔ تجاری یا تولیدی، مجوز هر مدل و نقطهٔ انتهایی را بررسی کنید.

## تنظیم نقطهٔ انتهایی میزبانی‌شده

فایل `.env.example` را به `.env` کپی کنید و `HF_TOKEN` و `HF_ENDPOINTS` را تنظیم کنید. نشانی‌ها باید HTTPS باشند؛ HTTP فقط برای localhost مجاز است. توکن‌ها در سمت سرور استفاده می‌شوند و از API برگردانده نمی‌شوند.

```dotenv
HF_TOKEN=hf_your_read_token
HF_ENDPOINTS=[{"id":"my-model","name":"My speech enhancer","repo":"owner/model","url":"https://my-endpoint.endpoints.huggingface.cloud","license":"See model card","languages":"See model card"}]
```

## اجرای نسخهٔ کدنویسی‌شده

نیازها: Python 3.11 به بالا و Node.js 20.19 به بالا یا 22.12 به بالا.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e ".[inworld]"
npm ci
```

API و رابط وب را در دو ترمینال جدا اجرا کنید:

```powershell
# ترمینال ۱
python -m uvicorn backend.app.main:app --reload

# ترمینال ۲
npm run dev
```

نشانی Vite معمولاً `http://localhost:5173` است. مستندات API در `http://localhost:8000/docs` قرار دارد.

کتابخانه‌های اختیاری اجرا:

```powershell
python -m pip install -e ".[resemble]"
python -m pip install -e ".[speechbrain]"
```

## Docker

```bash
docker build -t voice-enhance-studio .
docker run --rm -p 7860:7860 --env-file .env -v voice-model-cache:/root/.cache voice-enhance-studio
```

آدرس `http://localhost:7860` را باز کنید. تصویر Docker ادابتور Inworld را دارد، اما وزن مدل‌ها در آن نیستند.

## بررسی و ساخت

```powershell
python -m pytest
npm run lint
npm run build
.\build_windows.ps1 -ArtifactSuffix v1.0.0
Get-FileHash .\release\output\VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0-*.exe -Algorithm SHA256
Get-FileHash .\release\output\VoiceEnhanceStudio-1.0.0-Windows-x64-v1.0.0.zip -Algorithm SHA256
```

ساخت روی ویندوز x64 با ویندوز ۱۰/۱۱، Python 3.13، Node.js 22 و Inno Setup 6 انجام می‌شود.

## اطلاعات مجوز

- [LICENSE](LICENSE) فقط مواد اصلی پروژه را پوشش می‌دهد.
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) اجزا، قلم‌ها، runtimes و مدل‌ها را توضیح می‌دهد.
- مجوزهای اجزای شخص ثالث و مدل‌ها مستقل باقی می‌مانند.
- نسخه‌های عمومی قبلی که با مجوز MIT منتشر شده‌اند، همچنان مشمول آن مجوز تاریخی‌اند. تغییر مجوز کنونی، مجوز MIT گذشته را لغو نمی‌کند؛ مجوز جدید فقط بر انتشارهای آینده توسط دارندهٔ حق نشر اعمال می‌شود.

## پیوندهای مدل

- [Inworld Voice Isolator](https://huggingface.co/inworld/voice-isolator)
- [Resemble Enhance](https://huggingface.co/ResembleAI/resemble-enhance)
- [SepFormer DNS-4](https://huggingface.co/speechbrain/sepformer-dns4-16k-enhancement)
- [SepFormer WHAM!](https://huggingface.co/speechbrain/sepformer-wham16k-enhancement)
