# -*- coding: utf-8 -*-
"""One-off patch: isolate LTR runs (numbers, equations, Latin labels) inside RTL diagram boxes."""
import io, os

BASE = os.path.dirname(os.path.abspath(__file__))

def patch(fname, pairs):
    path = os.path.join(BASE, fname)
    s = io.open(path, encoding="utf-8").read()
    for old, new in pairs:
        if old not in s:
            raise SystemExit("NOT FOUND in %s: %r" % (fname, old[:70]))
        s = s.replace(old, new, 1)
    io.open(path, "w", encoding="utf-8").write(s)
    print("patched", fname, len(pairs))

ISO = '<span dir="ltr" style="unicode-bidi:isolate">%s</span>'

pairs_a = [
    # methodology step numbers
    ('<b>1. الدراسة والتحليل</b>', '<b><span dir="ltr">1.</span> الدراسة والتحليل</b>'),
    ('<b>2. تصميم النظام</b>', '<b><span dir="ltr">2.</span> تصميم النظام</b>'),
    ('<b>3. تصميم الخوارزمية</b>', '<b><span dir="ltr">3.</span> تصميم الخوارزمية</b>'),
    ('<b>4. التنفيذ المقترح</b>', '<b><span dir="ltr">4.</span> التنفيذ المقترح</b>'),
    ('<b>5. الاختبار والتقييم</b>', '<b><span dir="ltr">5.</span> الاختبار والتقييم</b>'),
    ('<b>6. التوثيق والمراجعة</b>', '<b><span dir="ltr">6.</span> التوثيق والمراجعة</b>'),
    # architecture risk formula
    ('<b>7. Risk Scoring Engine</b><small>Risk(x) = λ · p<sub>attack</sub>(x) + (1 − λ) · a(x) — دمج المخرجين في درجة خطورة موحدة</small>',
     '<b><span dir="ltr">7.</span> Risk Scoring Engine</b><small><span dir="ltr" style="unicode-bidi:isolate">Risk(x) = λ · p<sub>attack</sub>(x) + (1 − λ) · a(x)</span> — دمج المخرجين في درجة خطورة موحدة</small>'),
    # preprocessing numbered steps
    ('<b>1) فحص جودة البيانات</b>', '<b><span dir="ltr">1)</span> فحص جودة البيانات</b>'),
    ('<b>2) إزالة السجلات المكررة</b>', '<b><span dir="ltr">2)</span> إزالة السجلات المكررة</b>'),
    ('<b>3) معالجة القيم المفقودة</b>', '<b><span dir="ltr">3)</span> معالجة القيم المفقودة</b>'),
    ('<b>4) ترميز المتغيرات الفئوية</b>', '<b><span dir="ltr">4)</span> ترميز المتغيرات الفئوية</b>'),
    ('<b>5) تقسيم البيانات</b>', '<b><span dir="ltr">5)</span> تقسيم البيانات</b>'),
    ('<b>6) ملاءمة المعاملات على التدريب فقط</b>', '<b><span dir="ltr">6)</span> ملاءمة المعاملات على التدريب فقط</b>'),
    ('<b>7) تطبيق التطبيع (Scaling)</b>', '<b><span dir="ltr">7)</span> تطبيق التطبيع (Scaling)</b>'),
    # supervised: class weights + probability average
    ('<b>أوزان الفئات</b><small>w<sub>c</sub> = N / (K × n<sub>c</sub>)</small>',
     '<b>أوزان الفئات</b><small><span dir="ltr" style="unicode-bidi:isolate">w<sub>c</sub> = N / (K × n<sub>c</sub>)</span></small>'),
    ('<small>p<sub>attack</sub>(x) = (1/B) Σ<sub>b=1..B</sub> p<sub>b</sub>(هجوم | x)</small>',
     '<small><span dir="ltr" style="unicode-bidi:isolate">p<sub>attack</sub>(x) = (1/B) Σ<sub>b=1..B</sub> p<sub>b</sub>(attack | x)</span></small>'),
    ('<b>المخرج</b><small>p<sub>attack</sub>(x) ∈ [0, 1] يُغذّي محرك درجة الخطورة</small>',
     '<b>المخرج</b><small><span dir="ltr" style="unicode-bidi:isolate">p<sub>attack</sub>(x) ∈ [0, 1]</span> يُغذّي محرك درجة الخطورة</small>'),
    # isoforest normalization
    ('<small>a(x) = clip((s(x) − s<sub>min</sub>) / (s<sub>max</sub> − s<sub>min</sub>), 0, 1)</small>',
     '<small><span dir="ltr" style="unicode-bidi:isolate">a(x) = clip((s(x) − s<sub>min</sub>) / (s<sub>max</sub> − s<sub>min</sub>), 0, 1)</span></small>'),
    ('<b>المخرج</b><small>a(x) ∈ [0, 1]: درجة انحراف التدفق عن السلوك الطبيعي، تُغذّي محرك درجة الخطورة</small>',
     '<b>المخرج</b><small><span dir="ltr" style="unicode-bidi:isolate">a(x) ∈ [0, 1]</span>: درجة انحراف التدفق عن السلوك الطبيعي، تُغذّي محرك درجة الخطورة</small>'),
    # risk scoring formula + example
    ('<b>Risk(x) = λ · p<sub>attack</sub>(x) + (1 − λ) · a(x)</b><small>0 ≤ λ ≤ 1 · درجة خطورة موحدة في المجال [0,1]</small>',
     '<b><span dir="ltr" style="unicode-bidi:isolate">Risk(x) = λ · p<sub>attack</sub>(x) + (1 − λ) · a(x)</span></b><small><span dir="ltr" style="unicode-bidi:isolate">0 ≤ λ ≤ 1</span> · درجة خطورة موحدة في المجال <span dir="ltr">[0, 1]</span></small>'),
    ('<div class="note">مثال توضيحي افتراضي (ليس نتيجة تجربة): p<sub>attack</sub> = 0.70، a = 0.80، λ = 0.60 ← Risk = 0.60×0.70 + 0.40×0.80 = 0.74؛ وإذا كانت τ = 0.65 يُصدر النظام تنبيهاً.</div>',
     '<div class="note">مثال توضيحي افتراضي (ليس نتيجة تجربة): <span dir="ltr" style="unicode-bidi:isolate">p<sub>attack</sub> = 0.70, a = 0.80, λ = 0.60 → Risk = 0.60 × 0.70 + 0.40 × 0.80 = 0.74</span>؛ وعند <span dir="ltr">τ = 0.65</span> يُصدر النظام تنبيهاً.</div>'),
    # risk scoring threshold boxes
    ('<b>Risk(x) ≥ τ</b><small>تنبيه ALERT يُسجَّل ويُرتَّب حسب درجة الخطورة</small>',
     '<b><span dir="ltr" style="unicode-bidi:isolate">Risk(x) ≥ τ</span></b><small>تنبيه <span dir="ltr">ALERT</span> يُسجَّل ويُرتَّب حسب درجة الخطورة</small>'),
    ('<b>Risk(x) &lt; τ</b><small>تصنيف NORMAL وتسجيل التدفق في السجلات</small>',
     '<b><span dir="ltr" style="unicode-bidi:isolate">Risk(x) &lt; τ</span></b><small>تصنيف <span dir="ltr">NORMAL</span> وتسجيل التدفق في السجلات</small>'),
    # risk scoring component labels
    ('<div class="lbl" style="margin-top:8px">p<sub>attack</sub>(x) ∈ [0,1]</div>',
     '<div class="lbl" style="margin-top:8px"><span dir="ltr" style="unicode-bidi:isolate">p<sub>attack</sub>(x) ∈ [0, 1]</span></div>'),
    ('<div class="lbl" style="margin-top:8px">s(x) ← تطبيع ← a(x) ∈ [0,1]</div>',
     '<div class="lbl" style="margin-top:8px"><span dir="ltr" style="unicode-bidi:isolate">s(x) → normalize → a(x) ∈ [0, 1]</span></div>'),
    # alert flow comparison
    ('<b>Risk(x) ≥ τ ؟</b>', '<b><span dir="ltr" style="unicode-bidi:isolate">Risk(x) ≥ τ ?</span></b>'),
    ('<b>تنبيه عالي الخطورة</b><small>Risk قريب من 1 · يُعرض أولاً</small>',
     '<b>تنبيه عالي الخطورة</b><small><span dir="ltr">Risk</span> قريب من <span dir="ltr">1</span> · يُعرض أولاً</small>'),
    ('<small>فوق τ بمقدار محدود</small>', '<small>فوق <span dir="ltr">τ</span> بمقدار محدود</small>'),
    ('<small>فوق τ بالحد الأدنى</small>', '<small>فوق <span dir="ltr">τ</span> بالحد الأدنى</small>'),
    ('<small>وقت الاكتشاف · عنوان المصدر والوجهة (عند توفرهما) · خصائص التدفق · p<sub>attack</sub>(x) · a(x) · Risk(x) · سبب التنبيه · مصدر إشارة الكشف</small>',
     '<small>وقت الاكتشاف · عنوان المصدر والوجهة (عند توفرهما) · خصائص التدفق · <span dir="ltr" style="unicode-bidi:isolate">p<sub>attack</sub>(x)</span> · <span dir="ltr">a(x)</span> · <span dir="ltr">Risk(x)</span> · سبب التنبيه · مصدر إشارة الكشف</small>'),
]

pairs_b = [
    # usecase: none needed. DFD labels
    ('<b>P1: جمع التدفقات</b>', '<b><span dir="ltr">P1:</span> جمع التدفقات</b>'),
    ('<b>P2: استخراج الخصائص</b>', '<b><span dir="ltr">P2:</span> استخراج الخصائص</b>'),
    ('<b>P3: المعالجة المسبقة</b>', '<b><span dir="ltr">P3:</span> المعالجة المسبقة</b>'),
    ('<b>P4: المصنف الإشرافي</b><small>Random Forest ← p<sub>attack</sub>(x)</small>',
     '<b><span dir="ltr">P4:</span> المصنف الإشرافي</b><small><span dir="ltr" style="unicode-bidi:isolate">Random Forest → p<sub>attack</sub>(x)</span></small>'),
    ('<b>P5: كاشف الشذوذ</b><small>Isolation Forest ← a(x)</small>',
     '<b><span dir="ltr">P5:</span> كاشف الشذوذ</b><small><span dir="ltr" style="unicode-bidi:isolate">Isolation Forest → a(x)</span></small>'),
    ('<b>D1: مخزن سجلات التدفق</b>', '<b><span dir="ltr">D1:</span> مخزن سجلات التدفق</b>'),
    ('<b>D2: معاملات المعالجة T</b>', '<b><span dir="ltr">D2:</span> معاملات المعالجة <span dir="ltr">T</span></b>'),
    ('<b>P6: محرك درجة الخطورة</b><small>Risk(x) = λ·p + (1−λ)·a</small>',
     '<b><span dir="ltr">P6:</span> محرك درجة الخطورة</b><small><span dir="ltr" style="unicode-bidi:isolate">Risk(x) = λ·p + (1−λ)·a</span></small>'),
    ('<b>P7: إدارة التنبيهات</b><small>ALERT إذا Risk ≥ τ</small>',
     '<b><span dir="ltr">P7:</span> إدارة التنبيهات</b><small><span dir="ltr">ALERT</span> إذا <span dir="ltr" style="unicode-bidi:isolate">Risk ≥ τ</span></small>'),
    ('<b>D3: سجل التنبيهات والسجلات</b>', '<b><span dir="ltr">D3:</span> سجل التنبيهات والسجلات</b>'),
    ('<div class="note">الأسهم تمثّل مسار التدفق: بيانات من P1–P5 نحو P6، ثم قرار P7 وحفظه في D3، ثم عرضه لمحلل الأمن. المخازن D1–D3 تُقرأ وتُكتب من العمليات المجاورة لها.</div>',
     '<div class="note">الأسهم تمثّل مسار التدفق: بيانات من <span dir="ltr">P1–P5</span> نحو <span dir="ltr">P6</span>، ثم قرار <span dir="ltr">P7</span> وحفظه في <span dir="ltr">D3</span>، ثم عرضه لمحلل الأمن. المخازن <span dir="ltr">D1–D3</span> تُقرأ وتُكتب من العمليات المجاورة لها.</div>'),
    # sequence step numbers
    ('seq_row(["1. حزم / سجلات تدفق"', 'seq_row(["<span dir=\'ltr\'>1.</span> حزم / سجلات تدفق"'),
    ('seq_row(["", "2. سجل التدفق واستخراج x"', 'seq_row(["", "<span dir=\'ltr\'>2.</span> سجل التدفق واستخراج <span dir=\'ltr\'>x</span>"'),
    ('seq_row(["", "", "3. تنظيف وترميز وتطبيع"', 'seq_row(["", "", "<span dir=\'ltr\'>3.</span> تنظيف وترميز وتطبيع"'),
    ('seq_row(["", "", "4. متجه الخصائص z"', 'seq_row(["", "", "<span dir=\'ltr\'>4.</span> متجه الخصائص <span dir=\'ltr\'>z</span>"'),
    ('seq_row(["", "", "", "5. p<sub>attack</sub>(x)"', 'seq_row(["", "", "", "<span dir=\'ltr\'>5.</span> <span dir=\'ltr\'>p<sub>attack</sub>(x)</span>"'),
    ('seq_row(["", "", "", "", "6. s(x) ثم a(x)"', 'seq_row(["", "", "", "", "<span dir=\'ltr\'>6.</span> <span dir=\'ltr\'>s(x)</span> ثم <span dir=\'ltr\'>a(x)</span>"'),
    ('seq_row(["", "", "", "", "", "7. Risk(x)"', 'seq_row(["", "", "", "", "", "<span dir=\'ltr\'>7.</span> <span dir=\'ltr\'>Risk(x)</span>"'),
    ('seq_row(["", "", "", "", "", "", "8. مقارنة Risk بـ τ"]', 'seq_row(["", "", "", "", "", "", "<span dir=\'ltr\'>8.</span> مقارنة <span dir=\'ltr\'>Risk</span> بـ <span dir=\'ltr\'>τ</span>"]'),
    ('seq_row(["", "", "", "", "", "", "9. تنبيه ALERT وتسجيله"]', 'seq_row(["", "", "", "", "", "", "<span dir=\'ltr\'>9.</span> تنبيه <span dir=\'ltr\'>ALERT</span> وتسجيله"]'),
    ('seq_row(["", "", "", "", "", "", "10. عرض التنبيه مرتّباً"]', 'seq_row(["", "", "", "", "", "", "<span dir=\'ltr\'>10.</span> عرض التنبيه مرتّباً"]'),
    ('<div class="note">الخطوات 4–8 تنفَّذ لكل تدفق (أو لكل دفعة تدفقات) بعد اكتمال نافذة التجميع؛ والخطوات 9–10 تُنفَّذ فقط عند تجاوز العتبة.</div>',
     '<div class="note">الخطوات <span dir="ltr">4–8</span> تنفَّذ لكل تدفق (أو لكل دفعة تدفقات) بعد اكتمال نافذة التجميع؛ والخطوات <span dir="ltr">9–10</span> تُنفَّذ فقط عند تجاوز العتبة.</div>'),
    # confusion matrix formulas
    ('<div class="sub"><b>Accuracy</b><br>(TP+TN)/(TP+TN+FP+FN)</div>', '<div class="sub"><b>Accuracy</b><br><span dir="ltr" style="unicode-bidi:isolate">(TP+TN)/(TP+TN+FP+FN)</span></div>'),
    ('<div class="sub"><b>Precision</b><br>TP/(TP+FP)</div>', '<div class="sub"><b>Precision</b><br><span dir="ltr" style="unicode-bidi:isolate">TP/(TP+FP)</span></div>'),
    ('<div class="sub"><b>Recall / DR</b><br>TP/(TP+FN)</div>', '<div class="sub"><b>Recall / DR</b><br><span dir="ltr" style="unicode-bidi:isolate">TP/(TP+FN)</span></div>'),
    ('<div class="sub"><b>F1-score</b><br>2·P·R/(P+R)</div>', '<div class="sub"><b>F1-score</b><br><span dir="ltr" style="unicode-bidi:isolate">2·P·R/(P+R)</span></div>'),
    ('<div class="sub"><b>FPR</b><br>FP/(FP+TN)</div>', '<div class="sub"><b>FPR</b><br><span dir="ltr" style="unicode-bidi:isolate">FP/(FP+TN)</span></div>'),
    ('<div class="sub"><b>FNR</b><br>FN/(FN+TP)</div>', '<div class="sub"><b>FNR</b><br><span dir="ltr" style="unicode-bidi:isolate">FN/(FN+TP)</span></div>'),
]

patch("figures_a.py", pairs_a)
patch("figures_b.py", pairs_b)
