"""English -> Urdu labels. English text is the key; a missing key falls back to English."""

MISSING = set()  # filled at run time, used by the tests to find untranslated labels

UR = {
    # header and general
    "Civil quantity & cost estimator · cement, sand, crush, bricks, steel":
        "سول کوانٹٹی اور لاگت کا تخمینہ · سیمنٹ، ریت، کرش، اینٹیں، سریا",
    "Project name (optional)": "پروجیکٹ کا نام (ضروری نہیں)",
    "Prepared for (optional)": "کس کے لیے تیار کیا گیا (ضروری نہیں)",
    "Project location (province)": "پروجیکٹ کی لوکیشن (صوبہ)",
    "Choose province": "صوبہ منتخب کریں",
    "Please choose the project province first. The rates of that province are used for the estimate.":
        "پہلے پروجیکٹ کا صوبہ منتخب کریں۔ تخمینہ اسی صوبے کے ریٹ پر بنے گا۔",
    "Rates applied: {p}": "لاگو ریٹ: {p}",
    "Rates for this province are not fully set yet. Standard rates are used for the missing items.":
        "اس صوبے کے ریٹ ابھی مکمل نہیں ہیں۔ جو ریٹ موجود نہیں ان کے لیے عمومی ریٹ لگائے گئے ہیں۔",
    "How do you want to enter the work?": "کام کی تفصیل کیسے دینا چاہتے ہیں؟",
    "Quick estimate": "فوری تخمینہ",
    "Detailed (engineer)": "تفصیلی (انجینئر کے لیے)",
    # quick mode
    "Answer 5 simple questions": "5 آسان سوالوں کے جواب دیں",
    "Building length (ft)": "عمارت کی لمبائی (فٹ)",
    "Building width (ft)": "عمارت کی چوڑائی (فٹ)",
    "Number of floors": "منزلوں کی تعداد",
    "Rooms on one floor (with kitchen and baths)": "ایک منزل پر کمرے (کچن اور باتھ سمیت)",
    "Include plaster on walls": "دیواروں پر پلستر شامل کریں",
    "Change standard sizes and steel (optional)": "عمومی سائز اور سریا تبدیل کریں (ضروری نہیں)",
    "Wall height (ft)": "دیوار کی اونچائی (فٹ)",
    "Column spacing (ft)": "کالموں کا درمیانی فاصلہ (فٹ)",
    "Concrete mix": "کنکریٹ کا تناسب",
    "Column width (in)": "کالم کی چوڑائی (انچ)",
    "Column depth (in)": "کالم کی گہرائی (انچ)",
    "Column main bars": "کالم کے مین سریے کی تعداد",
    "Main bar dia (mm)": "مین سریے کا قطر (mm)",
    "Tie dia (mm)": "رِنگ کا قطر (mm)",
    "Tie spacing (in)": "رِنگ کا فاصلہ (انچ)",
    "Footing size (ft)": "فُٹنگ کا سائز (فٹ)",
    "Footing thickness (in)": "فُٹنگ کی موٹائی (انچ)",
    "Excavation depth (ft)": "کھدائی کی گہرائی (فٹ)",
    "Slab thickness (in)": "سلیب کی موٹائی (انچ)",
    "Plinth beam depth (in)": "پلنتھ بیم کی گہرائی (انچ)",
    "Roof beam depth (in)": "چھت کی بیم کی گہرائی (انچ)",
    "Beam width (in)": "بیم کی چوڑائی (انچ)",
    "Internal wall per room (ft)": "فی کمرہ اندرونی دیوار (فٹ)",
    "Footing steel (% of concrete)": "فُٹنگ کا سریا (کنکریٹ کا %)",
    "Beam steel (% of concrete)": "بیم کا سریا (کنکریٹ کا %)",
    "Slab steel (% of concrete)": "سلیب کا سریا (کنکریٹ کا %)",
    "This is a quick estimate with standard sizes. For an exact estimate from your drawings, contact Engr. Fazal Wazir: civil.engr.fazal@outlook.com":
        "یہ عمومی سائز پر مبنی فوری تخمینہ ہے۔ اپنے نقشے کے مطابق درست تخمینے کے لیے انجینئر فضل وزیر سے رابطہ کریں: civil.engr.fazal@outlook.com",
    # detailed mode
    "Enter your quantities": "اپنی مقدار درج کریں",
    "Footings": "فُٹنگ",
    "Columns": "کالم",
    "Beams": "بیم",
    "Slabs": "سلیب",
    "Walls & plaster": "دیواریں اور پلستر",
    "Other items": "دیگر آئٹمز",
    "Name": "نام",
    "Nos": "تعداد",
    "Length (ft)": "لمبائی (فٹ)",
    "Width (ft)": "چوڑائی (فٹ)",
    "Thickness (in)": "موٹائی (انچ)",
    "Steel % of concrete": "سریا (کنکریٹ کا %)",
    "Depth (in)": "گہرائی (انچ)",
    "Width (in)": "چوڑائی (انچ)",
    "Height (ft)": "اونچائی (فٹ)",
    "Main bars": "مین سریے",
    "Bar dia (mm)": "سریے کا قطر (mm)",
    "Total length (ft)": "کل لمبائی (فٹ)",
    "Area (sq ft)": "رقبہ (sq ft)",
    "Mix": "تناسب",
    "Openings sq ft": "دروازے کھڑکیاں sq ft",
    "Plaster sides": "پلستر کی طرفیں",
    "Item": "آئٹم",
    "Quantity": "مقدار",
    "Unit": "یونٹ",
    "Rate (Rs)": "ریٹ (روپے)",
    "Isolated footings. Excavation and PCC come from the same size. Add rows with the + at the bottom.":
        "الگ الگ فُٹنگ۔ کھدائی اور پی سی سی اسی سائز سے نکلتے ہیں۔ نیچے + سے نئی قطار بڑھائیں۔",
    "Column steel is exact: main bars with lap, and ties counted from spacing.":
        "کالم کا سریا درست نکلتا ہے: مین سریا لیپ سمیت اور رِنگ فاصلے کے حساب سے۔",
    "Total running length of each beam type (plinth, roof, lintel).":
        "ہر قسم کی بیم کی کل لمبائی (پلنتھ، چھت، لنٹل)۔",
    "Roof or floor slab. For exact steel use your bar bending schedule.":
        "چھت یا فرش کی سلیب۔ درست سریے کے لیے اپنا بار بینڈنگ شیڈول استعمال کریں۔",
    "Running length of each wall type. Openings are subtracted from the wall area. Openings can be added up, e.g. 3*3*7+4*4*4.":
        "ہر قسم کی دیوار کی کل لمبائی۔ دروازے کھڑکیاں دیوار کے رقبے سے منفی ہوتے ہیں۔ انہیں جمع بھی کر سکتے ہیں، مثلاً 3*3*7+4*4*4۔",
    "Tiles, paint, doors, electrical: quantity times rate.": "ٹائل، رنگ، دروازے، بجلی: مقدار ضرب ریٹ۔",
    # results
    "Result": "نتیجہ",
    "Total cost": "کل لاگت",
    "Cement": "سیمنٹ",
    "Sand": "ریت",
    "Crush": "کرش",
    "Bricks": "اینٹیں",
    "Steel": "سریا",
    "Rs {a} per sq ft of slab area": "{a} روپے فی sq ft سلیب رقبہ",
    "Add a slab to see rate per sq ft": "فی sq ft ریٹ دیکھنے کے لیے سلیب شامل کریں",
    "bags (50 kg), incl. wastage": "تھیلے (50 کلو)، ضیاع سمیت",
    "cft, incl. wastage": "cft، ضیاع سمیت",
    "nos, incl. wastage": "عدد، ضیاع سمیت",
    "kg ({t} tons), incl. wastage": "kg ({t} ٹن)، ضیاع سمیت",
    "Quantity of each item": "ہر آئٹم کی مقدار",
    "Element": "آئٹم",
    "Qty": "مقدار",
    "Cement bags": "سیمنٹ تھیلے",
    "Sand cft": "ریت cft",
    "Crush cft": "کرش cft",
    "Steel kg": "سریا kg",
    "Order quantity": "منگوانے کی مقدار",
    "Add footings, columns, beams, slabs or walls above.": "اوپر فُٹنگ، کالم، بیم، سلیب یا دیواریں شامل کریں۔",
    "Wall": "دیوار",
    "Thick": "موٹائی",
    "Net area sq ft": "صاف رقبہ sq ft",
    "Brick volume cft": "اینٹوں کا حجم cft",
    "Number of bricks (net)": "اینٹوں کی تعداد (صاف)",
    "Bricks + wastage": "اینٹیں + ضیاع",
    "Per sq ft": "فی sq ft",
    "Cost (Rs)": "لاگت (روپے)",
    "Total": "کل",
    "Add brick walls above to see the number of bricks.": "اینٹوں کی تعداد دیکھنے کے لیے اوپر دیواریں شامل کریں۔",
    "Cost sheet": "لاگت کی شیٹ",
    "Amount (Rs)": "رقم (روپے)",
    "Materials": "میٹیریل",
    "Estimate only. Final quantities depend on drawings and site conditions.":
        "یہ صرف تخمینہ ہے۔ حتمی مقدار نقشے اور سائٹ کے حالات پر منحصر ہے۔",
    "{c} bags | {b} bricks | {s} kg": "{c} تھیلے | {b} اینٹیں | {s} kg",
    # element and cost names
    "Excavation for footings": "فُٹنگ کی کھدائی",
    "PCC under footings": "فُٹنگ کے نیچے پی سی سی",
    "Footings (RCC)": "فُٹنگ (آر سی سی)",
    "Columns (RCC)": "کالم (آر سی سی)",
    "Beams (RCC)": "بیم (آر سی سی)",
    "Slabs (RCC)": "سلیب (آر سی سی)",
    "Brickwork": "اینٹوں کی چنائی",
    "Plaster": "پلستر",
    "Excavation labour": "کھدائی کی مزدوری",
    "Concrete labour": "کنکریٹ کی مزدوری",
    "Brickwork labour": "چنائی کی مزدوری",
    "Plaster labour": "پلستر کی مزدوری",
    "Steel fixing": "سریا باندھنے کی مزدوری",
    # buttons and sharing
    "📄 Download PDF report": "📄 پی ڈی ایف رپورٹ ڈاؤن لوڈ کریں",
    "📲 Send report on WhatsApp": "📲 رپورٹ واٹس ایپ پر بھیجیں",
    "Email the PDF": "پی ڈی ایف ای میل کریں",
    "Your email address": "آپ کا ای میل ایڈریس",
    "Your email is used only to send you this report. A copy goes to Engr. Fazal Wazir.":
        "آپ کی ای میل صرف یہ رپورٹ بھیجنے کے لیے استعمال ہوتی ہے۔ ایک کاپی انجینئر فضل وزیر کو بھی جاتی ہے۔",
    "Email me the PDF report": "پی ڈی ایف رپورٹ مجھے ای میل کریں",
    "Email limit reached for this visit. Please use the download button.":
        "اس وزٹ کے لیے ای میل کی حد پوری ہو گئی۔ براہِ کرم ڈاؤن لوڈ بٹن استعمال کریں۔",
    "Please enter a valid email address.": "براہِ کرم درست ای میل ایڈریس لکھیں۔",
    "Email sending is not available right now. Please download the PDF.":
        "ای میل بھیجنا اس وقت دستیاب نہیں۔ براہِ کرم پی ڈی ایف ڈاؤن لوڈ کریں۔",
    "Report sent to {e}. Please check your inbox and spam folder.":
        "رپورٹ {e} پر بھیج دی گئی ہے۔ اپنا ان باکس اور سپیم فولڈر دیکھ لیں۔",
    "Could not send the email. Please download the PDF instead.":
        "ای میل نہیں بھیجی جا سکی۔ براہِ کرم پی ڈی ایف ڈاؤن لوڈ کریں۔",
    "Quick estimate for a {L} x {W} ft building, {f} floor(s), {r} rooms per floor.":
        "{L} x {W} فٹ عمارت، {f} منزل، فی منزل {r} کمروں کا فوری تخمینہ۔",
    "Report text (copy)": "رپورٹ کا متن (کاپی)",
    "Quantity estimator": "کوانٹٹی تخمینہ",
    # report text (WhatsApp / email)
    "Quantity estimate": "کوانٹٹی کا تخمینہ",
    "Location": "لوکیشن",
    "bags": "تھیلے",
    "nos": "عدد",
    "tons": "ٹن",
    "all incl. wastage": "سب ضیاع سمیت",
    "cement": "سیمنٹ",
    "bricks": "اینٹیں",
    "steel": "سریا",
    "Bricks by wall": "دیوار کے حساب سے اینٹیں",
    "nos net": "عدد صاف",
    "with wastage": "ضیاع سمیت",
    "Total bricks": "کل اینٹیں",
    # menu and drawing upload
    "Upload drawing (DXF)":
        "ڈرائنگ اپ لوڈ کریں (DXF)",
    "AutoCAD drawing: use Save As and choose DXF. The reading appears on the main page.":
        "آٹو کیڈ ڈرائنگ کو Save As سے DXF میں محفوظ کریں۔ نتیجہ مین صفحے پر آئے گا۔",
    "Contact":
        "رابطہ",
    "For any question or an exact estimate from your drawings, email me.":
        "کسی سوال یا نقشے کے مطابق درست تخمینے کے لیے ای میل کریں۔",
    "Choose the province to get the report.":
        "رپورٹ کے لیے صوبہ منتخب کریں۔",
    "Drawing received. Choose the province to read it.":
        "ڈرائنگ مل گئی۔ پڑھنے کے لیے صوبہ منتخب کریں۔",
    "Send email":
        "ای میل بھیجیں",
    "DWG files cannot be read. In AutoCAD use Save As, choose DXF, then upload the DXF file.":
        "DWG فائل نہیں پڑھی جا سکتی۔ آٹو کیڈ میں Save As سے DXF بنا کر اپ لوڈ کریں۔",
    "The file is larger than 15 MB. Keep only the needed layers and save again.":
        "فائل 15 MB سے بڑی ہے۔ صرف ضروری لیئرز رکھ کر دوبارہ محفوظ کریں۔",
    "This drawing could not be read. Save it again as DXF and retry.":
        "ڈرائنگ نہیں پڑھی جا سکی۔ دوبارہ DXF میں محفوظ کر کے کوشش کریں۔",
    "No lines or shapes were found in this drawing.":
        "اس ڈرائنگ میں کوئی لائن یا شکل نہیں ملی۔",
    "Unit used in the drawing":
        "ڈرائنگ کا یونٹ",
    "Choose unit":
        "یونٹ منتخب کریں",
    "The file says its unit is: {u}. Check the size below.":
        "فائل کے مطابق یونٹ {u} ہے۔ نیچے سائز چیک کریں۔",
    "The file does not say which unit it uses. Please choose it.":
        "فائل میں یونٹ درج نہیں۔ خود منتخب کریں۔",
    "Footing layers":
        "فُٹنگ کی لیئرز",
    "Column layers":
        "کالم کی لیئرز",
    "Beam layers":
        "بیم کی لیئرز",
    "Slab layers":
        "سلیب کی لیئرز",
    "9 in wall layers":
        "9 انچ دیوار کی لیئرز",
    "4.5 in wall layers":
        "4.5 انچ دیوار کی لیئرز",
    "Choose which layers hold footings, columns, beams, slabs and walls.":
        "بتائیں کہ فُٹنگ، کالم، بیم، سلیب اور دیواریں کن لیئرز پر ہیں۔",
    "The same layer is chosen twice. Each layer can be used only once.":
        "ایک لیئر دو جگہ منتخب ہے۔ ہر لیئر صرف ایک بار استعمال ہو سکتی ہے۔",
    "Single centre line":
        "ایک درمیانی لائن",
    "Two lines (both faces)":
        "دو لائنیں (دونوں طرف)",
    "Walls are drawn as":
        "دیواریں کیسے بنی ہیں",
    "Beams are drawn as":
        "بیم کیسے بنی ہیں",
    "A plan does not show heights and thickness. Enter them here (feet and inches).":
        "پلان میں اونچائی اور موٹائی نہیں ہوتی۔ یہاں درج کریں (فٹ اور انچ)۔",
    "Column height (ft)":
        "کالم کی اونچائی (فٹ)",
    "Beam depth (in)":
        "بیم کی گہرائی (انچ)",
    "Total openings, all walls (sq ft)":
        "تمام دروازے کھڑکیاں (sq ft)",
    "Size of the chosen layers: {w} ft x {h} ft. Compare it with the dimensions on your drawing.":
        "منتخب لیئرز کا سائز: {w} فٹ x {h} فٹ۔ اپنے نقشے کی پیمائش سے ملائیں۔",
    "{n} open shapes on footing, column or slab layers were not counted. Draw them as closed polylines.":
        "{n} کھلی شکلیں شمار نہیں ہوئیں۔ فُٹنگ، کالم اور سلیب کو بند polyline سے بنائیں۔",
    "Nothing could be measured on the chosen layers.":
        "منتخب لیئرز پر کچھ ناپا نہیں جا سکا۔",
    "I checked: the size and unit are correct":
        "میں نے چیک کر لیا: سائز اور یونٹ درست ہیں",
    "Use these values (replaces the detailed tables)":
        "یہ مقداریں استعمال کریں (تفصیلی جدول بدل جائیں گے)",
    "Reading of the drawing":
        "ڈرائنگ سے حاصل مقداریں",
    "Values are in the detailed tables below. Check steel, mix and openings before using the result.":
        "مقداریں نیچے تفصیلی جدول میں ہیں۔ سریا، تناسب اور دروازے کھڑکیاں چیک کریں۔",
}


def make_t(lang):
    """Return a translate function. English returns the text unchanged."""
    if lang != "ur":
        return lambda s: s

    def t(s):
        if s in UR:
            return UR[s]
        MISSING.add(s)
        return s

    return t
