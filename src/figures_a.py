# -*- coding: utf-8 -*-
"""HAF-IDS diagrams: shared CSS and first group of figures (chapters 1, 3, 4)."""

CSS = """
*{box-sizing:border-box}
body{margin:0;font-family:'Noto Sans Arabic','Segoe UI',Arial,sans-serif;background:#fff;color:#0F243E;direction:rtl}
.wrap{width:%dpx;padding:26px 32px;background:#fff}
h1{font-size:23px;margin:0 0 20px;text-align:center;font-weight:700;color:#0F243E}
.box{border:2px solid #1F4E79;border-radius:10px;padding:11px 16px;background:#F4F8FC;text-align:center;font-size:17px;line-height:1.55}
.box b{display:block;font-size:18px;margin-bottom:3px;color:#0F243E}
.box small{display:block;font-size:14px;color:#3C5A78;margin-top:3px}
.sub{border:1.5px solid #5B8DB8;background:#fff;border-radius:8px;padding:9px 12px;font-size:15px;text-align:center;line-height:1.5}
.arrow{text-align:center;font-size:21px;color:#1B6B7A;line-height:1;margin:7px 0}
.row{display:flex;gap:18px;justify-content:center;align-items:stretch}
.col{flex:1}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.grid3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px}
.accent{border-color:#1B6B7A;background:#EAF5F4}
.navy{background:#0F243E;color:#fff;border-color:#0F243E}
.navy b{color:#fff}
.navy small{color:#CFE0F0}
.gold{border-color:#8A6D1F;background:#FBF6E6}
.note{font-size:14px;color:#4A4A4A;text-align:center;margin-top:16px;line-height:1.6}
.tag{display:inline-block;font-size:13px;border:1px solid #1B6B7A;color:#1B6B7A;border-radius:20px;padding:1px 10px;margin:0 4px}
.lbl{font-size:14px;color:#3C5A78;text-align:center;margin-bottom:4px}
.actor{font-size:16px;text-align:center;padding:8px;border:2px solid #1F4E79;border-radius:8px;background:#F4F8FC}
.uc{border:1.5px solid #1B6B7A;border-radius:24px;background:#EAF5F4;padding:8px 12px;font-size:15px;text-align:center;margin:7px 0}
.lane{border:1.5px solid #5B8DB8;border-radius:8px;background:#F7FAFD;padding:8px;font-size:15px;text-align:center;font-weight:700}
.seqrow{display:grid;grid-template-columns:repeat(%d,1fr);gap:8px;align-items:center;margin:9px 0}
.seq{border:1.5px solid #1B6B7A;background:#EAF5F4;border-radius:7px;padding:7px 6px;font-size:14px;text-align:center;line-height:1.4}
.step{border:1.5px solid #1F4E79;border-radius:8px;background:#F4F8FC;padding:8px 10px;font-size:15px;text-align:center;line-height:1.45}
.step b{color:#0F243E}
.legend{display:flex;gap:18px;justify-content:center;flex-wrap:wrap;font-size:14px;color:#333;margin-top:12px}
.chip{display:inline-block;width:16px;height:12px;border-radius:3px;border:1px solid #333;vertical-align:middle;margin-left:5px}
"""

def page(body, width=1380):
    css = CSS.replace("%d", str(width))
    return ("<html dir='rtl'><head><meta charset='utf-8'><style>"
            + css + "</style></head><body><div class='wrap'>" + body + "</div></body></html>")


# ---------------------------------------------------------------- Fig 1-1
methodology = """
<h1>منهجية العمل ومراحل تطوير نظام HAF-IDS</h1>
<div class="grid3">
  <div class="box"><b><span dir="ltr">1.</span> الدراسة والتحليل</b><small>مراجعة الأدبيات، تحليل أنظمة IDS، دراسة مجموعات البيانات وتحديد الفجوة البحثية</small></div>
  <div class="box"><b><span dir="ltr">2.</span> تصميم النظام</b><small>البنية المعمارية، المكونات، مخططات التدفق، المتطلبات الوظيفية وغير الوظيفية</small></div>
  <div class="box"><b><span dir="ltr">3.</span> تصميم الخوارزمية</b><small>معادلات الدمج، عتبة التنبيه، معالجة عدم التوازن، Pseudocode</small></div>
</div>
<div class="arrow">↓</div>
<div class="grid3">
  <div class="box accent"><b><span dir="ltr">4.</span> التنفيذ المقترح</b><small>تجهيز البيانات، تدريب Random Forest و Isolation Forest، بناء محرك درجة الخطورة</small></div>
  <div class="box accent"><b><span dir="ltr">5.</span> الاختبار والتقييم</b><small>التحقق المتقاطع، مقاييس الأداء، اختبار التعميم، اختبارات المتانة</small></div>
  <div class="box accent"><b><span dir="ltr">6.</span> التوثيق والمراجعة</b><small>تفسير النتائج، تفسير التنبيهات، حدود النظام، التوصيات والأعمال المستقبلية</small></div>
</div>
<div class="note">المراحل 1–3 هي المنجزة في نسخة البحث الحالية (تصميم نظري)، أما المراحل 4–6 فهي خطة تنفيذ وتقييم مستقبلية.</div>
"""

# ---------------------------------------------------------------- Fig 3-1
architecture = """
<h1>البنية المعمارية لنظام HAF-IDS</h1>
<div class="grid3">
  <div class="sub">نسخة مرآة من المنفذ<br>(SPAN / Mirror Port)</div>
  <div class="sub">سجلات تدفق الشبكة<br>(NetFlow / IPFIX)</div>
  <div class="sub">ملفات تتبّع الحزم<br>(PCAP)</div>
</div>
<div class="arrow">↓</div>
<div class="box"><b>1. Network Traffic Collection</b><small>استقبال الحزم أو سجلات التدفق وتجميعها في تدفقات ثنائية الاتجاه خلال نافذة زمنية</small></div>
<div class="arrow">↓</div>
<div class="box"><b>2. Flow Feature Extraction</b><small>Protocol · Flow Duration · Packet Count · Byte Count · Forward/Backward Rates · Direction · Timing</small></div>
<div class="arrow">↓</div>
<div class="box"><b>3. Data Preprocessing</b><small>تنظيف السجلات · معالجة القيم المفقودة والمكررة · ترميز المتغيرات الفئوية · تطبيع الخصائص</small></div>
<div class="arrow">↓</div>
<div class="box"><b>4. Feature Engineering</b><small>اختيار الخصائص وبناء خصائص مشتقة وإزالة الخصائص شديدة الارتباط</small></div>
<div class="arrow">↓</div>
<div class="grid2">
  <div class="box accent"><b>5. Supervised Classifier</b><small>Random Forest<br>يُقدّر p<sub>attack</sub>(x): احتمال أن التدفق ينتمي لهجوم معروف</small></div>
  <div class="box accent"><b>6. Anomaly Detection Engine</b><small>Isolation Forest<br>يُقدّر a(x): درجة انحراف التدفق عن السلوك الطبيعي بعد التطبيع</small></div>
</div>
<div class="arrow">↓</div>
<div class="box gold"><b><span dir="ltr">7.</span> Risk Scoring Engine</b><small><span dir="ltr" style="unicode-bidi:isolate">Risk(x) = λ · p<sub>attack</sub>(x) + (1 − λ) · a(x)</span> — دمج المخرجين في درجة خطورة موحدة</small></div>
<div class="arrow">↓</div>
<div class="box"><b>8. Alert Management</b><small>مقارنة درجة الخطورة بالعتبة τ · ترتيب التنبيهات تنازلياً حسب الخطورة · تسجيل بيانات التنبيه</small></div>
<div class="arrow">↓</div>
<div class="box"><b>9. Logging and Monitoring</b><small>سجلات النظام · مؤشرات التشغيل (زمن الكشف، المعالج، الذاكرة) · واجهة مراجعة لمحلل الأمن</small></div>
"""

# ---------------------------------------------------------------- Fig 4-1
traffic_workflow = """
<h1>تدفق معالجة حركة الشبكة في HAF-IDS</h1>
<div class="grid3">
  <div class="box"><b>حزم الشبكة</b><small>رؤوس الحزم (IP, TCP/UDP, ICMP)</small></div>
  <div class="box"><b>سجلات التدفق</b><small>NetFlow / IPFIX / سجلات مُصدَّرة</small></div>
  <div class="box"><b>بيانات مجموعات معيارية</b><small>UNSW-NB15 · CICIDS2017 · CICIoT2023 · BoT-IoT</small></div>
</div>
<div class="arrow">↓</div>
<div class="box"><b>بناء سجل التدفق (Flow Record)</b><small>تجميع الحزم التي تشترك في (IP المصدر، IP الوجهة، المنفذ المصدر، المنفذ الوجهة، البروتوكول) خلال نافذة زمنية</small></div>
<div class="arrow">↓</div>
<div class="grid3">
  <div class="sub"><b>خصائص أساسية</b><br>Protocol · Duration<br>Packet Count · Byte Count</div>
  <div class="sub"><b>خصائص معدلات</b><br>Forward Rate · Backward Rate<br>Bytes/s · Packets/s</div>
  <div class="sub"><b>خصائص اتجاه وتوقيت</b><br>Connection Direction<br>Inter-arrival Time · Start/End Time</div>
</div>
<div class="arrow">↓</div>
<div class="box accent"><b>متجه الخصائص x</b><small>يُمرَّر إلى مكوّني الكشف (المصنف الإشرافي وكاشف الشذوذ) ثم إلى محرك درجة الخطورة</small></div>
<div class="note">استقبال الحزم مباشرة يتطلب صلاحيات مراقبة على مستوى الواجهة، أما سجلات التدفق فتوفّر مدخلات أخف لا تحتاج إلى محتوى الاتصال.</div>
"""

# ---------------------------------------------------------------- Fig 4-2
preprocessing = """
<h1>مخطط المعالجة المسبقة للبيانات</h1>
<div class="box"><b>البداية: سجلات التدفق الخام</b><small>من مجموعة بيانات معيارية أو من مصدر تدفقات حيّ</small></div>
<div class="arrow">↓</div>
<div class="step"><b><span dir="ltr">1)</span> فحص جودة البيانات</b> — توحيد أسماء الأعمدة، التحقق من أنواع القيم، رصد القيم الشاذة غير المنطقية (مثل مدة سالبة)</div>
<div class="arrow">↓</div>
<div class="step"><b><span dir="ltr">2)</span> إزالة السجلات المكررة</b> — حذف التكرار التام مع توثيق عدده ونسبته</div>
<div class="arrow">↓</div>
<div class="step"><b><span dir="ltr">3)</span> معالجة القيم المفقودة</b> — حذف العمود إذا تجاوزت نسبة الفقد حده، أو التعويض بالوسيط/المنوال للخصائص العددية والفئوية</div>
<div class="arrow">↓</div>
<div class="step"><b><span dir="ltr">4)</span> ترميز المتغيرات الفئوية</b> — One-Hot Encoding للبروتوكول والاتجاه والخدمة، أو Label Encoding عند الحاجة</div>
<div class="arrow">↓</div>
<div class="step"><b><span dir="ltr">5)</span> تقسيم البيانات</b> — Training / Validation / Test مع الحفاظ على نسب الفئات (Stratified Split)</div>
<div class="arrow">↓</div>
<div class="step"><b><span dir="ltr">6)</span> ملاءمة المعاملات على التدريب فقط</b> — حساب المتوسط والانحراف أو الحد الأدنى والأقصى من مجموعة التدريب وحدها</div>
<div class="arrow">↓</div>
<div class="step"><b><span dir="ltr">7)</span> تطبيق التطبيع (Scaling)</b> — StandardScaler أو Min-Max على مجموعات التحقق والاختبار بالمعاملات المحفوظة نفسها</div>
<div class="arrow">↓</div>
<div class="box accent"><b>مخرجات المعالجة</b><small>مصفوفة خصائص رقمية نظيفة + معاملات محفوظة T قابلة لإعادة التطبيق على التدفقات الجديدة</small></div>
<div class="note">الترتيب مقصود لمنع Data Leakage: لا تُحسب أي إحصائية من بيانات الاختبار قبل تدريب النموذج.</div>
"""

# ---------------------------------------------------------------- Fig 4-3
supervised = """
<h1>سير عمل المصنف الإشرافي (Random Forest)</h1>
<div class="grid2">
  <div class="box"><b>بيانات تدريب موسومة</b><small>Normal + أنواع الهجمات المعروفة</small></div>
  <div class="box"><b>أوزان الفئات</b><small><span dir="ltr" style="unicode-bidi:isolate">w<sub>c</sub> = N / (K × n<sub>c</sub>)</span></small></div>
</div>
<div class="arrow">↓</div>
<div class="box"><b>تدريب الغابة العشوائية</b><small>B شجرة قرار · عيّنات Bootstrap · اختيار عشوائي لمجموعة خصائص عند كل انقسام</small></div>
<div class="arrow">↓</div>
<div class="grid3">
  <div class="sub"><b>شجرة 1</b><br>تصويت جزئي</div>
  <div class="sub"><b>شجرة 2</b><br>تصويت جزئي</div>
  <div class="sub"><b>شجرة B</b><br>تصويت جزئي</div>
</div>
<div class="arrow">↓</div>
<div class="box accent"><b>متوسط الاحتمالات</b><small><span dir="ltr" style="unicode-bidi:isolate">p<sub>attack</sub>(x) = (1/B) Σ<sub>b=1..B</sub> p<sub>b</sub>(attack | x)</span></small></div>
<div class="arrow">↓</div>
<div class="grid2">
  <div class="box"><b>تدفق جديد x</b><small>يُمرَّر عبر الأشجار المدرَّبة</small></div>
  <div class="box gold"><b>المخرج</b><small><span dir="ltr" style="unicode-bidi:isolate">p<sub>attack</sub>(x) ∈ [0, 1]</span> يُغذّي محرك درجة الخطورة</small></div>
</div>
<div class="note">تُدرَّب الغابة مرة واحدة على مجموعة التدريب، ويُحفظ النموذج مع معاملات المعالجة T لاستخدامهما في الاستدلال على التدفقات الجديدة.</div>
"""

# ---------------------------------------------------------------- Fig 4-4
isoforest = """
<h1>سير عمل كاشف الشذوذ (Isolation Forest)</h1>
<div class="box"><b>بيانات التدريب</b><small>تدفقات طبيعية في الغالب (يُفضّل أن تكون خالية من الهجمات أو منخفضة التلوث)</small></div>
<div class="arrow">↓</div>
<div class="box"><b>بناء مجموعة من أشجار العزل</b><small>في كل شجرة: عيّنة فرعية عشوائية ثم انقسامات عشوائية على خاصية وقيمة عشوائية حتى انعزال العينة</small></div>
<div class="arrow">↓</div>
<div class="box"><b>حساب طول المسار h(x)</b><small>التدفق الشاذ ينعزل بمسارات أقصر لأنه يقع في مناطق منعزلة من فضاء الخصائص</small></div>
<div class="arrow">↓</div>
<div class="box accent"><b>درجة الشذوذ الخام s(x)</b><small>دالة تعتمد على متوسط طول المسار E[h(x)] مقارنة بالطول المتوقع c(n) لعيّنة بحجم n</small></div>
<div class="arrow">↓</div>
<div class="box"><b>التطبيع باستخدام حدود بيانات التحقق</b><small><span dir="ltr" style="unicode-bidi:isolate">a(x) = clip((s(x) − s<sub>min</sub>) / (s<sub>max</sub> − s<sub>min</sub>), 0, 1)</span></small></div>
<div class="arrow">↓</div>
<div class="box gold"><b>المخرج</b><small><span dir="ltr" style="unicode-bidi:isolate">a(x) ∈ [0, 1]</span>: درجة انحراف التدفق عن السلوك الطبيعي، تُغذّي محرك درجة الخطورة</small></div>
<div class="note">يُستخدم Autoencoder بديلاً: يُدرَّب على الحركة الطبيعية ثم يُقاس خطأ إعادة البناء كدرجة شذوذ، مع تطبيع مماثل.</div>
"""

# ---------------------------------------------------------------- Fig 4-5
risk_scoring = """
<h1>آلية الدمج الهجين وحساب درجة الخطورة</h1>
<div class="grid2">
  <div class="box accent"><b>المصنف الإشرافي</b><small>Random Forest</small><div class="lbl" style="margin-top:8px"><span dir="ltr" style="unicode-bidi:isolate">p<sub>attack</sub>(x) ∈ [0, 1]</span></div></div>
  <div class="box accent"><b>كاشف الشذوذ</b><small>Isolation Forest</small><div class="lbl" style="margin-top:8px"><span dir="ltr" style="unicode-bidi:isolate">s(x) → normalize → a(x) ∈ [0, 1]</span></div></div>
</div>
<div class="arrow">↓</div>
<div class="grid2">
  <div class="sub">وزن λ للمصنف الإشرافي</div>
  <div class="sub">وزن (1 − λ) لكاشف الشذوذ</div>
</div>
<div class="arrow">↓</div>
<div class="box gold"><b><span dir="ltr" style="unicode-bidi:isolate">Risk(x) = λ · p<sub>attack</sub>(x) + (1 − λ) · a(x)</span></b><small><span dir="ltr" style="unicode-bidi:isolate">0 ≤ λ ≤ 1</span> · درجة خطورة موحدة في المجال <span dir="ltr">[0, 1]</span></small></div>
<div class="arrow">↓</div>
<div class="grid2">
  <div class="box navy"><b><span dir="ltr" style="unicode-bidi:isolate">Risk(x) ≥ τ</span></b><small>تنبيه <span dir="ltr">ALERT</span> يُسجَّل ويُرتَّب حسب درجة الخطورة</small></div>
  <div class="box"><b><span dir="ltr" style="unicode-bidi:isolate">Risk(x) &lt; τ</span></b><small>تصنيف <span dir="ltr">NORMAL</span> وتسجيل التدفق في السجلات</small></div>
</div>
<div class="note">مثال توضيحي افتراضي (ليس نتيجة تجربة): <span dir="ltr" style="unicode-bidi:isolate">p<sub>attack</sub> = 0.70, a = 0.80, λ = 0.60 → Risk = 0.60 × 0.70 + 0.40 × 0.80 = 0.74</span>؛ وعند <span dir="ltr">τ = 0.65</span> يُصدر النظام تنبيهاً.</div>
"""

# ---------------------------------------------------------------- Fig 4-6
alert_flow = """
<h1>سير عمل إنشاء التنبيهات وتصنيفها</h1>
<div class="box"><b>تدفق x بعد المعالجة</b></div>
<div class="arrow">↓</div>
<div class="box accent"><b><span dir="ltr" style="unicode-bidi:isolate">Risk(x) ≥ τ ?</span></b><small>مقارنة درجة الخطورة الموحدة بعتبة التنبيه المحددة من بيانات التحقق</small></div>
<div class="arrow">↓</div>
<div class="grid3">
  <div class="box navy"><b>تنبيه عالي الخطورة</b><small><span dir="ltr">Risk</span> قريب من <span dir="ltr">1</span> · يُعرض أولاً</small></div>
  <div class="box gold"><b>تنبيه متوسط الخطورة</b><small>فوق <span dir="ltr">τ</span> بمقدار محدود</small></div>
  <div class="box"><b>تنبيه منخفض الخطورة</b><small>فوق <span dir="ltr">τ</span> بالحد الأدنى</small></div>
</div>
<div class="arrow">↓</div>
<div class="box"><b>حقول التنبيه المُسجَّلة</b><small>وقت الاكتشاف · عنوان المصدر والوجهة (عند توفرهما) · خصائص التدفق · <span dir="ltr" style="unicode-bidi:isolate">p<sub>attack</sub>(x)</span> · <span dir="ltr">a(x)</span> · <span dir="ltr">Risk(x)</span> · سبب التنبيه · مصدر إشارة الكشف</small></div>
<div class="arrow">↓</div>
<div class="box"><b>مراجعة محلل الأمن</b><small>تأكيد التنبيه أو رفضه · تحديث التسميات عند توفر دليل مؤكد</small></div>
<div class="arrow">↓</div>
<div class="box accent"><b>سجل مُتحقَّق منه</b><small>يُستخدم لاحقاً في إعادة التدريب المحكوم بعد مراجعة بشرية</small></div>
<div class="note">التنبيه إشارة تستدعي المراجعة ولا يثبت وحده وقوع اختراق.</div>
"""
