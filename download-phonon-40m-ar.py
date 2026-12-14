# -*- coding: utf-8 -*-
"""
تنزيل ملفات موديل Phonon-40m-ar (العربي) كما يحتاجها تطبيق Android TTS.
الموديل gated: لازم توافق الأول على شروطه من صفحة Hugging Face،
وتحط Read Token بتاعك في متغير البيئة HF_TOKEN (ما تبعتهوش في الشات لأي حد).

التشغيل:
    pip install -U huggingface_hub
    set HF_TOKEN=<your-read-token>      (Windows PowerShell: $env:HF_TOKEN="<your-read-token>")
    python download-phonon-40m-ar.py
الناتج: مجلد phonon-40m-ar فيه 4 ملفات جاهزة للاستيراد في تطبيق Phonon TTS
على التليفون (Import a checkpoint folder).
"""
import os

from huggingface_hub import hf_hub_download

MODEL_ID = "gradium/phonon-40m-ar"
FILES = [
    "config.json",
    "tokenizer.json",
    "model.q8.gguf",             # الأوزان q8_0 (74.6 MB) - دي اللي بيستخدمها التطبيق
    "default-voice.safetensors", # الصوت الافتراضي المدمج
]
LOCAL_DIR = "phonon-40m-ar"

token = os.environ.get("HF_TOKEN")  # اختياري لو عامل hf auth login قبل كده
for name in FILES:
    path = hf_hub_download(
        MODEL_ID, name, local_dir=LOCAL_DIR, token=token
    )
    print(f"OK  {name} -> {path}")

print("\nتمام. انسخ مجلد", LOCAL_DIR, "للتليفون (داخل فولدر جوه Download)،")
print("وفي تطبيق Phonon TTS اختار Import a checkpoint folder وحدّده.")
