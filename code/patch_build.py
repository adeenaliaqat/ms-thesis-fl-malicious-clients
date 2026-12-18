import re
p = r"C:\Users\muhammad.subhan\Downloads\Thesis\code\build_pdf.py"
s = open(p, encoding="utf8").read()
a = s.index("    # keep a caption")
b = s.index("    HTML.write_text(h")
new = '''    cap = r"<p>(?:<[^>]+>)*(?:Table|Figure) \\d+\\.\\d+\\..*?</p>"
    h = re.sub(r"(" + cap + r"\\s*)(<table.*?</table>)", r'<div class="keep">\\1\\2</div>', h, flags=re.S)
    h = re.sub(r"(?<!<div class=\\"keep\\">)(<table.*?</table>)(\\s*" + cap + r")", r'<div class="keep">\\1\\2</div>', h, flags=re.S)
'''
open(p, "w", encoding="utf8").write(s[:a] + new + s[b:])
