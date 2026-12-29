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
    # login
    "Please log in to use the estimator": "تخمینہ استعمال کرنے کے لیے براہِ کرم لاگ اِن کریں",
    "Log in": "لاگ اِن",
    "Create account": "نیا اکاؤنٹ بنائیں",
    "Forgot password": "پاس ورڈ بھول گئے",
    "Email": "ای میل",
    "Password": "پاس ورڈ",
    "Log out": "لاگ آؤٹ",
    "Signed in as": "لاگ اِن ای میل",
    "Send password reset link": "پاس ورڈ ری سیٹ کا لنک بھیجیں",
    "Please enter your email and password.": "براہِ کرم ای میل اور پاس ورڈ لکھیں۔",
    "Email or password is wrong.": "ای میل یا پاس ورڈ غلط ہے۔",
    "This account is disabled. Please contact Engr. Fazal Wazir.": "یہ اکاؤنٹ بند ہے۔ براہِ کرم انجینئر فضل وزیر سے رابطہ کریں۔",
    "This email already has an account. Please log in.": "اس ای میل کا اکاؤنٹ پہلے سے موجود ہے۔ براہِ کرم لاگ اِن کریں۔",
    "Password must be at least 6 characters.": "پاس ورڈ کم از کم 6 حروف کا ہونا چاہیے۔",
    "Too many attempts. Please try again after a few minutes.": "بہت زیادہ کوششیں ہو گئیں۔ چند منٹ بعد دوبارہ کوشش کریں۔",
    "Login is not enabled yet. Please contact Engr. Fazal Wazir.": "لاگ اِن ابھی فعال نہیں ہے۔ براہِ کرم انجینئر فضل وزیر سے رابطہ کریں۔",
    "Something went wrong. Please try again.": "کچھ گڑبڑ ہو گئی۔ براہِ کرم دوبارہ کوشش کریں۔",
    "Please verify your email first. Check your inbox and spam folder.": "پہلے اپنی ای میل ویریفائی کریں۔ ان باکس اور سپیم فولڈر دیکھیں۔",
    "Account created. We sent a verification link to your email. Verify it, then log in.": "اکاؤنٹ بن گیا۔ آپ کی ای میل پر ویریفکیشن لنک بھیجا ہے۔ اسے ویریفائی کر کے لاگ اِن کریں۔",
    "If this email has an account, a reset link has been sent. Check your inbox and spam folder.": "اگر اس ای میل کا اکاؤنٹ ہے تو ری سیٹ کا لنک بھیج دیا گیا ہے۔ ان باکس اور سپیم فولڈر دیکھیں۔",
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
