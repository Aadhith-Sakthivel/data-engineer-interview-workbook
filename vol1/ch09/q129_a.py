import unicodedata

def clean_display(s):
    """Canonical Unicode form, trimmed, single spaces."""
    s = unicodedata.normalize("NFC", s)
    return " ".join(s.split())

def match_key(s):
    """For comparing only; never stored as the value."""
    return clean_display(s).casefold()

a, b = "Jos\u00e9", "Jose\u0301"          # composed, decomposed
print(a == b, len(a), len(b))
print(clean_display(a) == clean_display(b))

print(repr(clean_display("  Asha   Menon ")))
print(match_key("ASHA MENON") == match_key("asha menon"))
print("Stra\u00dfe".lower() == "strasse",
      match_key("Stra\u00dfe") == match_key("STRASSE"))

code = " 007 "
print(repr(code.strip()), repr(str(int(code))))
