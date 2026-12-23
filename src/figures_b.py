# -*- coding: utf-8 -*-
"""HAF-IDS diagrams: use case, DFD, sequence, confusion matrix."""

from figures_a import (page, methodology, architecture, traffic_workflow, preprocessing,
                       supervised, isoforest, risk_scoring, alert_flow)

# ---------------------------------------------------------------- Fig 3-2 Use Case
usecase = """
<h1>مخطط حالات الاستخدام لنظام HAF-IDS</h1>
<div style="display:grid;grid-template-columns:200px 1fr 190px;gap:18px;align-items:center">
  <div>
    <div class="actor">محلل الأمن<br><small style="font-size:13px;color:#3C5A78">Security Analyst</small></div>
    <div class="actor" style="margin-top:16px">مسؤول النظام<br><small style="font-size:13px;color:#3C5A78">System Admin</small></div>
  </div>
  <div style="border:2px solid #0F243E;border-radius:14px;padding:16px 20px;background:#FBFCFE">
    <div style="text-align:center;font-weight:700;font-size:17px;margin-bottom:10px">نظام HAF-IDS</div>
    <div class="uc">مراقبة حركة الشبكة واستقبال سجلات التدفق</div>
    <div class="uc">استخراج خصائص التدفق ومعالجة البيانات مسبقاً</div>
    <div class="uc">تصنيف الهجمات المعروفة (Random Forest)</div>
    <div class="uc">كشف الشذوذ (Isolation Forest)</div>
    <div class="uc">حساب درجة الخطورة ودمج النتائج</div>
    <div class="uc">عرض التنبيهات مرتّبة حسب الخطورة</div>
    <div class="uc">مراجعة التنبيه وتأكيده أو رفضه</div>
    <div class="uc">عرض سجلات النظام ومؤشرات التشغيل</div>
    <div class="uc">ضبط عتبة التنبيه ووزن الدمج λ</div>
    <div class="uc">تحديث النماذج بعد مراجعة بشرية</div>
  </div>
  <div>
    <div class="sub" style="font-size:14px">مصادر البيانات<br><small>تدفقات حيّة / مجموعات بيانات</small></div>
    <div class="sub" style="font-size:14px;margin-top:16px">محلّل بشري<br><small>يؤكد التسميات</small></div>
  </div>
</div>
<div class="legend"><span>الفاعلون: محلل الأمن (يراجع التنبيهات)، مسؤول النظام (يضبط المعاملات ويحدّث النماذج)، ومصادر البيانات (تغذّي النظام بالتدفقات).</span></div>
"""

# ---------------------------------------------------------------- Fig 3-3 DFD
dfd = """
<h1>مخطط تدفق البيانات (DFD - المستوى الأول)</h1>
<div class="grid2" style="align-items:start">
  <div>
    <div class="box"><b>مصدر خارجي</b><small>حركة الشبكة / سجلات التدفق</small></div>
    <div class="arrow">↓</div>
    <div class="box accent"><b><span dir="ltr">P1:</span> جمع التدفقات</b><small>تجميع الحزم في سجلات تدفق</small></div>
    <div class="arrow">↓</div>
    <div class="box accent"><b><span dir="ltr">P2:</span> استخراج الخصائص</b><small>بناء متجه الخصائص x</small></div>
    <div class="arrow">↓</div>
    <div class="box"><b><span dir="ltr">P3:</span> المعالجة المسبقة</b><small>تنظيف · ترميز · تطبيع</small></div>
    <div class="arrow">↓</div>
    <div class="grid2">
      <div class="box accent"><b><span dir="ltr">P4:</span> المصنف الإشرافي</b><small><span dir="ltr" style="unicode-bidi:isolate">Random Forest → p<sub>attack</sub>(x)</span></small></div>
      <div class="box accent"><b><span dir="ltr">P5:</span> كاشف الشذوذ</b><small><span dir="ltr" style="unicode-bidi:isolate">Isolation Forest → a(x)</span></small></div>
    </div>
  </div>
  <div>
    <div class="box" style="background:#F7FAFD"><b><span dir="ltr">D1:</span> مخزن سجلات التدفق</b><small>تدفقات خام ومنظّفة</small></div>
    <div class="arrow">↓</div>
    <div class="box" style="background:#F7FAFD"><b><span dir="ltr">D2:</span> معاملات المعالجة <span dir="ltr">T</span></b><small>محفوظة من مرحلة التدريب</small></div>
    <div class="arrow">↓</div>
    <div class="box gold"><b><span dir="ltr">P6:</span> محرك درجة الخطورة</b><small><span dir="ltr" style="unicode-bidi:isolate">Risk(x) = λ·p + (1−λ)·a</span></small></div>
    <div class="arrow">↓</div>
    <div class="box"><b><span dir="ltr">P7:</span> إدارة التنبيهات</b><small><span dir="ltr">ALERT</span> إذا <span dir="ltr" style="unicode-bidi:isolate">Risk ≥ τ</span></small></div>
    <div class="arrow">↓</div>
    <div class="box"><b><span dir="ltr">D3:</span> سجل التنبيهات والسجلات</b><small>وقت · خصائص · سبب · مصدر الإشارة</small></div>
  </div>
</div>
<div class="arrow">↓</div>
<div class="box navy"><b>محلل الأمن</b><small>يراجع التنبيهات ويحدّد أولويات التعامل معها</small></div>
<div class="note">الأسهم تمثّل مسار التدفق: بيانات من <span dir="ltr">P1–P5</span> نحو <span dir="ltr">P6</span>، ثم قرار <span dir="ltr">P7</span> وحفظه في <span dir="ltr">D3</span>، ثم عرضه لمحلل الأمن. المخازن <span dir="ltr">D1–D3</span> تُقرأ وتُكتب من العمليات المجاورة لها.</div>
"""

# ---------------------------------------------------------------- Fig 3-4 Sequence
def seq_row(cells):
    n = len(cells)
    out = "<div class='seqrow' style='grid-template-columns:repeat(%d,1fr)'>" % n
    for c in cells:
        out += ("<div class='seq'>%s</div>" % c) if c else "<div></div>"
    return out + "</div>"

sequence = """
<h1>مخطط تسلسل العمليات لمعالجة تدفق شبكي</h1>
""" + seq_row([
    "مصدر التدفق", "الجمع والاستخراج", "المعالجة المسبقة",
    "المصنف الإشرافي", "كاشف الشذوذ", "محرك درجة الخطورة", "إدارة التنبيهات"
]).replace("class='seq'", "class='lane'") + "".join([
    seq_row(["<span dir='ltr'>1.</span> حزم / سجلات تدفق", "", "", "", "", "", ""]),
    seq_row(["", "<span dir='ltr'>2.</span> سجل التدفق واستخراج <span dir='ltr'>x</span>", "", "", "", "", ""]),
    seq_row(["", "", "<span dir='ltr'>3.</span> تنظيف وترميز وتطبيع", "", "", "", ""]),
    seq_row(["", "", "<span dir='ltr'>4.</span> متجه الخصائص <span dir='ltr'>z</span>", "", "", "", ""]),
    seq_row(["", "", "", "<span dir='ltr' style='unicode-bidi:isolate'>5. p<sub>attack</sub>(x)</span>", "", "", ""]),
    seq_row(["", "", "", "", "<span dir='ltr' style='unicode-bidi:isolate'>6. s(x) → a(x)</span>", "", ""]),
    seq_row(["", "", "", "", "", "<span dir='ltr'>7.</span> <span dir='ltr'>Risk(x)</span>", ""]),
    seq_row(["", "", "", "", "", "", "<span dir='ltr'>8.</span> مقارنة <span dir='ltr'>Risk</span> بـ <span dir='ltr'>τ</span>"]),
    seq_row(["", "", "", "", "", "", "<span dir='ltr'>9.</span> تنبيه <span dir='ltr'>ALERT</span> وتسجيله"]),
    seq_row(["", "", "", "", "", "", "<span dir='ltr'>10.</span> عرض التنبيه مرتّباً"]),
]) + """
<div class="note">الخطوات <span dir="ltr">4–8</span> تنفَّذ لكل تدفق (أو لكل دفعة تدفقات) بعد اكتمال نافذة التجميع؛ والخطوات <span dir="ltr">9–10</span> تُنفَّذ فقط عند تجاوز العتبة.</div>
"""

# ---------------------------------------------------------------- Fig 5-1 Confusion Matrix
def cell(val, label, color, fg="#0F243E"):
    return ("<div style='border:2px solid #0F243E;border-radius:10px;background:%s;color:%s;"
            "padding:16px 8px;text-align:center'><div style='font-size:26px;font-weight:700'>%s</div>"
            "<div style='font-size:15px;margin-top:4px'>%s</div></div>" % (color, fg, val, label))

confusion = """
<h1>مصفوفة الالتباس (Confusion Matrix) لتصنيف التدفقات</h1>
<div style="display:grid;grid-template-columns:150px 1fr 1fr;gap:12px;align-items:center">
  <div></div>
  <div style="text-align:center;font-weight:700;font-size:16px">تنبؤ: هجوم (Positive)</div>
  <div style="text-align:center;font-weight:700;font-size:16px">تنبؤ: طبيعي (Negative)</div>
  <div style="font-weight:700;font-size:16px;text-align:center;line-height:1.5">الحقيقة:<br>هجوم</div>
  """ + cell("TP", "هجوم صحيح: هجوم أُبلغ عنه", "#D9EAD3") + cell("FN", "هجوم فائت: هجوم صُنّف طبيعياً", "#F4CCCC") + """
  <div style="font-weight:700;font-size:16px;text-align:center;line-height:1.5">الحقيقة:<br>طبيعي</div>
  """ + cell("FP", "إنذار كاذب: طبيعي أُبلغ عنه", "#FCE5CD") + cell("TN", "طبيعي صحيح: طبيعي صُنّف طبيعياً", "#D9EAD3") + """
</div>
<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-top:18px">
  <div class="sub"><b>Accuracy</b><br><span dir="ltr" style="unicode-bidi:isolate">(TP+TN)/(TP+TN+FP+FN)</span></div>
  <div class="sub"><b>Precision</b><br><span dir="ltr" style="unicode-bidi:isolate">TP/(TP+FP)</span></div>
  <div class="sub"><b>Recall / DR</b><br><span dir="ltr" style="unicode-bidi:isolate">TP/(TP+FN)</span></div>
  <div class="sub"><b>F1-score</b><br><span dir="ltr" style="unicode-bidi:isolate">2·P·R/(P+R)</span></div>
  <div class="sub"><b>FPR</b><br><span dir="ltr" style="unicode-bidi:isolate">FP/(FP+TN)</span></div>
  <div class="sub"><b>FNR</b><br><span dir="ltr" style="unicode-bidi:isolate">FN/(FN+TP)</span></div>
</div>
<div class="note">يُبنى الجدول من مجموعة الاختبار المستقلة؛ وعند التقييم متعدد الفئات تُحسب المقاييس لكل فئة ثم تُؤخذ المتوسطات (Macro / Weighted).</div>
"""

# ---------------------------------------------------------------- Fig 4-7 threshold
threshold = """
<h1>تحديد عتبة التنبيه τ من بيانات التحقق</h1>
<div class="grid3">
  <div class="box"><b>مجموعة التدريب</b><small>تدريب النماذج + أوزان الفئات</small></div>
  <div class="box accent"><b>مجموعة التحقق</b><small>اختيار λ و τ</small></div>
  <div class="box"><b>مجموعة الاختبار</b><small>قياس الأداء النهائي فقط</small></div>
</div>
<div class="arrow">↓</div>
<div class="box"><b>حساب Risk(x) لكل تدفق في مجموعة التحقق</b><small>باستخدام النماذج المدرَّبة ووزن الدمج λ</small></div>
<div class="arrow">↓</div>
<div class="grid2">
  <div class="sub"><b>مسح قيم τ</b><br>من 0 إلى 1 بخطوة صغيرة، ورصد Precision وRecall وFPR</div>
  <div class="sub"><b>اختيار τ*</b><br>حسب هدف التشغيل: حد أدنى للاستدعاء أو حد أقصى للإنذارات الكاذبة</div>
</div>
<div class="arrow">↓</div>
<div class="box gold"><b>تثبيت (λ, τ*)</b><small>ثم تقييم النظام على مجموعة الاختبار دون تعديلهما</small></div>
<div class="note">لا تُختار العتبة من نتائج الاختبار النهائي، لأن ذلك يُفقد التقييم مصداقيته.</div>
"""

FIGURES = [
    ("fig1_methodology", "منهجية العمل", methodology, 1380),
    ("fig3_architecture", "البنية المعمارية", architecture, 1380),
    ("fig4_traffic", "تدفق معالجة حركة الشبكة", traffic_workflow, 1380),
    ("fig4_preprocessing", "المعالجة المسبقة", preprocessing, 1200),
    ("fig4_supervised", "سير عمل المصنف الإشرافي", supervised, 1200),
    ("fig4_isoforest", "سير عمل كاشف الشذوذ", isoforest, 1200),
    ("fig4_risk", "آلية الدمج الهجين", risk_scoring, 1200),
    ("fig4_alert", "سير عمل التنبيهات", alert_flow, 1200),
    ("fig3_usecase", "مخطط حالات الاستخدام", usecase, 1300),
    ("fig3_dfd", "مخطط تدفق البيانات", dfd, 1300),
    ("fig3_sequence", "مخطط التسلسل", sequence, 1400),
    ("fig5_confusion", "مصفوفة الالتباس", confusion, 1200),
    ("fig4_threshold", "تحديد عتبة التنبيه", threshold, 1200),
]
