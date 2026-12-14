# بناء تطبيق Phonon TTS (محرك نطق أندرويد) — خطوات إعادة البناء

الخطوات اللي اتعملت لبناء الـ APK من السورس الرسمي
<https://github.com/gradium-ai/xn-ptts> (مجلد `android/tts-engine`،
الـ package بتاعه `ai.gradium.phonon.tts`):

1. `git clone https://github.com/gradium-ai/xn-ptts.git`
2. تثبيت Android command-line tools + منصّة 36 + build-tools + NDK ‏r28
   عن طريق `sdkmanager`.
3. `cargo install cargo-ndk` وإضافة هدفي Rust:
   `aarch64-linux-android` و`x86_64-linux-android`.
4. بناء المكتبة الأصلية (على ويندوز من Git Bash، لأن `android/build.sh` سكربت bash):

   ```bash
   export ANDROID_NDK_HOME=".../android-sdk/ndk/28.2.13676358"
   ./android/build.sh
   ```

5. بناء التطبيق:

   ```bash
   cd android
   export ANDROID_HOME=".../android-sdk"
   ./gradlew :tts-engine:assembleDebug
   ```

   الناتج:
   `android/tts-engine/build/outputs/apk/debug/tts-engine-debug.apk`

## الـ APK النهائي المبني فعليًا على هذا الجهاز

- الملف: `Phonon-TTS-0.8.5-engine.apk` (في نفس مجلد البناء ده)،
  نسخة Release (`tts-engine-release.apk`) بـ package `ai.gradium.phonon.tts`،
  versionName‏ `0.8.5`،‏ minSdk 24، targetSdk 36، الحجم 21.3 MB.
- SHA-256: `7761F67CA67501EB8825CFC9785B019A820917EA0DDB2DD9F286866329F61738`
  (وفيه ملف `.sha256` جنبه بنفس الهاش).
- اتحقق منه بـ `apksigner verify` (ناجح، توقيع Android Debug — ده توقيع
  البناء الشخصي، بيتركب عادي على التليفون نفسه) وبـ `aapt2 dump badging`.
- تعديل محلي واحد على السورس الرسمي: إضافة `abiFilters` ‏("arm64-v8a", "x86_64")
  في `android/tts-engine/build.gradle.kts` (زي ما دليل Android الرسمي بيوصي)
  عشان `libptts_ffi.so` موجود للمعماريتين دول بس. الـ APK فيه فعليًا:
  `lib/arm64-v8a/libptts_ffi.so` و`lib/x86_64/libptts_ffi.so`.
- الـ APK **من غير موديل** (الـ engine بس). الموديل العربي بينزل لوحده
  (قسم «تنزيل الموديل» تحت) وبيتستورد من داخل التطبيق.

## تنزيل الموديل العربي للتليفون

استخدم `download-phonon-40m-ar.py` في نفس المجلد (يحتاج موافقة على شروط
الموديل في Hugging Face +‏ Read Token في متغير `HF_TOKEN`)، أو نزّل يدويًا الـ 4 ملفات:
`config.json`، `tokenizer.json`، `model.q8.gguf`، `default-voice.safetensors`.

كود Transformers اللي في وصف المهمة (`AutoProcessor` / `GradiumPhononTTSForConditionalGeneration`)
ده **مش** طريقة تحميل للتطبيق: ده تشغيل للموديل بـ PyTorch على كمبيوتر/نوت بوك
عشان تجرّب صوت وتولّد ملف WAV. تطبيق أندرويد بيستخدم نفس ملفات الموديل الخام
عن طريق مكتبة Rust (`libptts_ffi.so`)، من غير Transformers ولا Python.

## بعد تثبيت الـ APK على التليفون

## تحديث: البناء المدمج بالموديل (Bundled APK)

1. طبّق باتش `patches/bundled-model.patch` على كلون `xn-ptts` (بيضيف هوك
   `ensureInstalled` في `ModelStore.await`، و`Model.installBundled`، وتشغيله من
   `SettingsActivity` و`DataActivity`، و`versionCode = 2` و`noCompress` وفلتر
   المعماريات في `build.gradle.kts`).
2. حط الملفات الأربعة في `android/tts-engine/src/main/assets/model/` بالأسماء
   بالظبط: `config.json`، `tokenizer.json`، `model.q8.gguf`،
   `default-voice.safetensors`.
3. ابنِ الـ Release: `./gradlew :tts-engine:assembleRelease` — الناتج
   `Phonon-TTS-0.8.5-AR-bundled.apk` (92.9MB، versionCode‏ 2، ‏SHA-256:
   `33C6ADA27D5C6ABA7BE0147E621456877C3C233A1C1497CE432BA1E14993050E`).
   اتحقق إن بصمة كل ملف أصول جوه الـ APK مطابقة للأصل (مقارنة SHA-256 لكل entry).
4. على التليفون: ثبّت الـ APK وافتح التطبيق مرة — بيستخرج الموديل المدمج تلقائيًا
   (~75MB) وبيبقى جاهز من غير Import. الأوزان مش بتت-commit في الريبو أبدًا،
   الـ APK المدمج بينزل كـ Release asset بس.

1. افتح Phonon TTS ← **Import a checkpoint folder** ← اختار فولدر `phonon-40m-ar`.
   (ده مسار النسخة العادية من غير موديل مدمج؛ النسخة المدمجة بتستخرجه بنفسها.)
2. إعدادات التليفون ← Text-to-speech output ← المحرك المفضّل = **Phonon TTS**، اللغة = **العربية**.
3. في Moon+ Reader افتح الكتاب ← Read aloud/Speak، واختار الصوت `ar-default`.
