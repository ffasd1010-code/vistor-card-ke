#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_env_js.py — توليد assets/js/firebase-env.js من متغيّرات البيئة
--------------------------------------------------------------------
يُستخدم عند النشر على استضافة ثابتة (Netlify) حيث لا يوجد خادم يحقن
الإعدادات في الصفحة. يقرأ متغيّرات البيئة FIREBASE_* (أو ملف .env محلياً)
ويكتب ملفاً يحتوي الإعدادات العامة فقط:

    window.__FIREBASE_ENV__ = { apiKey: "...", ... };

ملاحظة أمنية: الإعدادات العامة لـ Firebase (apiKey/projectId/...) ليست سرّية —
تصميم Firebase يعتبر apiKey معرّفاً عاماً، والحماية عبر قواعد الأمان. لكن الملف
يتضمّن أيضاً بيانات حساب اللوحة (FIREBASE_PANEL_EMAIL/PASSWORD) لأن موقع العملاء
يحتاجها للمصادقة التلقائية مع Firestore (تسجيل الدخول المجهول معطّل في المشروع).
لهذا الملف **مستثنى من Git** ويُولَّد عند البناء من متغيّرات بيئة المنصة.

الاستخدام:
    python3 build_env_js.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import firebase_config  # noqa: E402

OUT = os.path.join(ROOT, 'assets', 'js', 'firebase-env.js')


PLACEHOLDER_SITE_URL = 'https://althenayanfarms.app'
OG_IMAGE = '/assets/images/og-share.png'


def rewrite_site_url():
    """على الاستضافة الثابتة: يكتب النطاق الفعلي (SITE_URL) مكان النطاق الافتراضي
    في وسوم المشاركة (og:image/canonical/og:url) داخل كل صفحات HTML، فلا تحتاج
    تعديلاً يدوياً عند تغيير اسم الرابط. بدون SITE_URL لا يُغيَّر شيء."""
    site = firebase_config.site_url(default='')
    if not site or site.rstrip('/') == PLACEHOLDER_SITE_URL:
        return 0
    site = site.rstrip('/')
    changed = 0
    for name in sorted(os.listdir(ROOT)):
        if not name.endswith('.html'):
            continue
        path = os.path.join(ROOT, name)
        with open(path, encoding='utf-8') as f:
            text = f.read()
        if PLACEHOLDER_SITE_URL not in text:
            continue
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text.replace(PLACEHOLDER_SITE_URL, site))
        changed += 1
    print('حُدّث نطاق المشاركة في %d صفحة -> %s' % (changed, site))
    return 0


def build():
    # client_env يتضمن بيانات حساب اللوحة لأن موقع العملاء يحتاجها للمصادقة
    # التلقائية مع Firestore (تسجيل الدخول المجهول معطّل في هذا المشروع).
    cfg = firebase_config.client_env()
    content = ('// مولّد آلياً من متغيّرات البيئة (build_env_js.py) — لا تُعدّله يدوياً\n'
               'window.__FIREBASE_ENV__ = ' + json.dumps(cfg, ensure_ascii=False) + ';\n')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(content)
    if not cfg.get('apiKey'):
        print('تحذير: FIREBASE_API_KEY فارغ — اضبط متغيّرات البيئة قبل النشر.')
    print('كُتب %s' % os.path.relpath(OUT, ROOT))
    rewrite_site_url()
    return 0


if __name__ == '__main__':
    sys.exit(build())
