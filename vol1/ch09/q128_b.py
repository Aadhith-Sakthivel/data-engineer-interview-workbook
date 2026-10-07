import re

loose = re.compile(r"ORD-(\w{2})-(\d{4})-(\d{6})")
ref = "ORD-IN-2026-000\u0661\u0662\u0663"
m = loose.fullmatch(ref)
print(m is not None, int(m.group(3)))
print(re.fullmatch(r"\d+", "\u0660\u0661", re.ASCII))
