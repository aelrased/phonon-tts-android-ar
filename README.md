# Phonon TTS Android — بنية عربية (Arabic build)

تطبيق **Phonon TTS** كـ محرك نطق لنظام أندرويد (Android Text-to-Speech engine)،
مبني من السورس الرسمي [`gradium-ai/xn-ptts`](https://github.com/gradium-ai/xn-ptts)
(تطبيق `android/tts-engine`، الـ package بتاعه `ai.gradium.phonon.tts`)،
وبيدعم موديل العربي [`gradium/phonon-40m-ar`](https://huggingface.co/gradium/phonon-40m-ar)
عشان يقرأ الكتب العربية بصوت طبيعي **على التليفون نفسه، من غير نت**.

الاستخدام المقصود: تطبيقات القراءة زي **Moon+ Reader** (وأي تطبيق بيستخدم
Android `TextToSpeech`) تقرأ الكتاب بصوت الموديل ده بعد ما يتعمل محرك النطق الافتراضي.

## تحميل الـ APK

من صفحة [Releases](https://github.com/aelrased/phonon-tts-android-ar/releases)
نزّل **`Phonon-TTS-0.8.5-engine.apk`** (Release ‏`v0.8.5-ar`).

| البند | القيمة |
|---|---|
| الحجم | 21.3 MB |
| Package | `ai.gradium.phonon.tts` |
| نسخة التطبيق | 0.8.5 (نفس نسخة الـ runtime) |
| أندرويد | 7.0 فأعلى (minSdk 24)، targetSdk 36 |
| المعمارية | `arm64-v8a` و`x86_64` بس (بيحتاج ARMv8.2‏ dotprod/FP16 — أغلب الموبايلات من 2019) |
| التوقيع | Android Debug (توقيع البناء الشخصي) — بيتركب عادي |

SHA-256 للملف:

```
7761F67CA67501EB8825CFC9785B019A820917EA0DDB2DD9F286866329F61738
```

(نفس الهاش موجود كمان في ملف `Phonon-TTS-0.8.5-engine.apk.sha256` وفي أصول الـ Release.)

> الـ APK ده **محرك النطق بس، من غير موديل**. الموديل العربي (حوالي 74.6 MB)
> بينزل لوحده وبيتستورد جوه التطبيق — شوف القسم اللي تحت.

## تثبيت الموديل العربي على التليفون

الموديل **gated** على Hugging Face ورخصته **CC BY-NC 4.0** (غير تجاري):
سجّل دخول، وافق على شروطه من صفحته، ونزّل الـ 4 ملفات دول في فولدر واحد:
`config.json`، `tokenizer.json`، `model.q8.gguf`، `default-voice.safetensors`.

- يدويًا: من تبويب **Files** في صفحة الموديل.
- بالكود: السكربت [`download-phonon-40m-ar.py`](download-phonon-40m-ar.py)
  (محتاج `pip install -U huggingface_hub` وRead Token في متغير البيئة `HF_TOKEN`
  — **ما تشاركش التوكن في الشات أو في أي ريبو**).

بعدين على التليفون:

1. ثبّت الـ APK (اسم التطبيق «Phonon TTS»).
2. انسخ فولدر الموديل على التليفون (مثلًا `Download/phonon-40m-ar`).
3. افتح التطبيق ← **Import a checkpoint folder** ← اختار الفولدر (أول تحميل للموديل ممكن ياخد لحد دقيقة).
4. إعدادات التليفون ← إمكانية الوصول / لغة النظام ← **إخراج النص إلى كلام (Text-to-speech output)** ← المحرك المفضّل = **Phonon TTS**، واللغة = **العربية**.
5. في Moon+ Reader افتح الكتاب ← **Read aloud / Speak** ← اختار الصوت `ar-default`.
   ولو الصوت بيقف مع قفل الشاشة، استثنِ Moon+ وPhonon TTS من Battery Optimization.

ملحوظة: سلايدرات سرعة/نبرة الصوت في النظام وMoon+ **مش بتأثر** مع المحرك ده حاليًا
(محدودية موثقة في الريبو الرسمي — الـ engine بيتجاهل speech rate وpitch).

## البناء من السورس

الخطوات الكاملة بالعربي في [`BUILD-AR.md`](BUILD-AR.md). المختصر:

```bash
git clone https://github.com/gradium-ai/xn-ptts.git
cd xn-ptts
cargo install cargo-ndk
export ANDROID_NDK_HOME=/مسار/الـNDK   # r28 أو أحدث
./android/build.sh                      # بيبني libptts_ffi.so
cd android
export ANDROID_HOME=/مسار/الـSDK        # منصّة 36
./gradlew :tts-engine:assembleRelease
```

التعديلات المحلية على الريبو الرسمي (كلها في باتش واحد
[`patches/bundled-model.patch`](patches/bundled-model.patch)، بيتطبق بـ `git apply`):

- فلتر معماريات `abiFilters = ["arm64-v8a", "x86_64"]` و`versionCode = 2` و
  `noCompress` لملفات الموديل في `android/tts-engine/build.gradle.kts`
  (لأن `libptts_ffi.so` موجود للمعماريتين دول بس).
- كود استخراج موديل مدمج في الـ APK عند أول تشغيل: هوك `ensureInstalled`
  في `ModelStore.await`، وتنفيذ `Model.installBundled` اللي بينسخ
  `assets/model` لمجلد التطبيق عبر نفس مسار `Model.install` الرسمي.

## البناء المدمج (APK فيه الموديل)

عشان تعمل نسخة الـ APK المدمج فيها الموديل وتركب وتشتغل على طول:

1. طبّق الباتش اللي فوق على كلون `xn-ptts`.
2. حط ملفات الموديل الأربعة في `android/tts-engine/src/main/assets/model/`
   **بالأسماء بالظبط**: `config.json`، `tokenizer.json`، `model.q8.gguf`،
   `default-voice.safetensors` (لو ملف الصوت نازل باسم مكرر الامتداد،
   عدّل اسمه لده — المهم الاسم النهائي جوه الأصول يبقى `default-voice.safetensors`).
3. ابنِ الـ Release عادي: `./gradlew :tts-engine:assembleRelease`.

أول مرة التطبيق يشتغل (فتح التطبيق، سؤال إعدادات النظام عن اللغات، أو أول طلب
نطق من Moon+) بيستخرج الأصول دي مرة واحدة (~75MB، محتاج مساحة فاضية قدها)
بعد كده الموديل جاهز من غير أي استيراد يدوي. النسخة المدمجة المنشورة هنا هي
Release ‏`v0.8.5-ar-bundled` وملفها `Phonon-TTS-0.8.5-AR-bundled.apk`
(92.9MB، SHA-256:
`33C6ADA27D5C6ABA7BE0147E621456877C3C233A1C1497CE432BA1E14993050E`).
الأوزان نفسها **مش في سورس الريبو** — بتتحط محليًا وقت البناء بس.

## التراخيص

- كود الـ runtime والتطبيق من [`gradium-ai/xn-ptts`](https://github.com/gradium-ai/xn-ptts):
 MIT أو Apache-2.0 (شوف `LICENSE-MIT` و`LICENSE-APACHE` هناك).
- أوزان الموديل [`gradium/phonon-40m-ar`](https://huggingface.co/gradium/phonon-40m-ar):
  **CC BY-NC 4.0** (غير تجاري) — مش موجودة في سورس الريبو، وموجودة بس
  جوه الـ APK المدمج في الـ Release المذكور فوق (للمشاركة غير التجارية).
- الـ APK ده مبني محليًا من السورس المذكور لأعلى وموقّع بتوقيع Debug شخصي،
  للاستخدام الشخصي على الجهاز.

## التحقق من البناء

اتعمل فعليًا على Windows بـ JDK 21 + Rust + NDK r28.2 + منصّة 36، وتم التحقق من
الناتج بـ `apksigner verify` و`aapt2 dump badging` (الـ package والنسخة والـ minSdk
و`native-code` ‏`arm64-v8a`/`x86_64` ووجود `lib/arm64-v8a/libptts_ffi.so` و
`lib/x86_64/libptts_ffi.so` جوه الـ APK). لسه ما اتجرّبش على تليفون فعلي —
لو جرّبته، بلّغني بالنتيجة لو احتجت تعديل.
