# تعريف الـ 20 خلية: (اسم العمود في Access، الاسم المعروض للمستخدم والوحدة)
CELL_DEFINITIONS = [
    ("Cell_1", "1. درجة الحرارة (°C)"),
    ("Cell_2", "2. الكفاءة التشغيلية (%)"),
    ("Cell_3", "3. الجهد الكهربائي (V)"),
    ("Cell_4", "4. التيار الكهربائي (A)"),
    ("Cell_5", "5. القدرة الفعالة (kW)"),
    ("Cell_6", "6. القدرة الظاهرية (kVA)"),
    ("Cell_7", "7. معامل القدرة (PF)"),
    ("Cell_8", "8. التردد الكهربائي (Hz)"),
    ("Cell_9", "9. ضغط البخار / الغاز (Bar)"),
    ("Cell_10", "10. ضغط الهواء (Bar)"),
    ("Cell_11", "11. تدفق الوقود (L/h)"),
    ("Cell_12", "12. مستوى خزان الوقود (%)"),
    ("Cell_13", "13. حرارة العادم (°C)"),
    ("Cell_14", "14. حرارة زيت التبريد (°C)"),
    ("Cell_15", "15. ضغط الزيت (Bar)"),
    ("Cell_16", "16. سرعة الدوران (RPM)"),
    ("Cell_17", "17. الرطوبة النسبية (%)"),
    ("Cell_18", "18. ساعات التشغيل (Hrs)"),
    ("Cell_19", "19. نسبة الحمل (%)"),
    ("Cell_20", "20. ملاحظات / حالة الوحدة"),
]

DB_CELL_COLS = [item[0] for item in CELL_DEFINITIONS]
DISPLAY_LABELS = [item[1] for item in CELL_DEFINITIONS]
DB_TO_LABEL = dict(CELL_DEFINITIONS)
LABEL_TO_DB = {label: db_col for db_col, label in CELL_DEFINITIONS}