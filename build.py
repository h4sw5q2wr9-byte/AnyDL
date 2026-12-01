#!/usr/bin/env python3
"""Build AnyDL.cherri from AnyDL.cherri.in.

Fills in the embedded files (anydl.py zipped, the welcome page), the version from
anydl.py, and the menu rows: @@CARD(Title|Subtitle|icon)@@ becomes a vCard
with icons/<icon>.png as its picture, which Shortcuts shows as a contact in
"Choose from List". The subtitle may contain {@variables}.

Compile and sign the result at https://playground.cherrilang.org
(paste AnyDL.cherri, press build, then Sign Shortcut), or use tools/.
"""
import base64
import pathlib
import re

here = pathlib.Path(__file__).parent


def b64(path):
    return base64.b64encode((here / path).read_bytes()).decode()


def script_zip_b64():
    """anydl.py in a zip (about a third of its size), the same bytes every
    build: a fixed date and no extra fields."""
    import io
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        info = zipfile.ZipInfo("anydl.py", date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, (here / "anydl.py").read_bytes())
    return base64.b64encode(buf.getvalue()).decode()


def merge_rows(text):
    """Join consecutive `@menu += "@@CARD(...)@@"` lines into one.

    Each line is two Shortcuts actions (a text and Add to Variable), so a
    seven-row menu took fourteen before it showed; one text with all the
    rows takes two. The rows stay separate lines in AnyDL.cherri.in."""
    row = re.compile(r'^(\s*)@(\w+) \+= "(@@CARD\(.*\)@@)"\s*$')
    out, group = [], None
    for line in text.split("\n") + [""]:
        m = row.match(line)
        if group and m and (m.group(1), m.group(2)) == group[0]:
            group[1].append(m.group(3))
            continue
        if group:
            indent, name = group[0]
            out.append('%s@%s += "%s"' % (indent, name, "\\n".join(group[1])))
            group = None
        if m:
            group = [(m.group(1), m.group(2)), [m.group(3)]]
        else:
            out.append(line)
    return "\n".join(out[:-1])


def card(match):
    title, subtitle, icon = (part.strip() for part in match.groups())
    for text in (title, subtitle):
        if any(c in text for c in ';"\\'):
            raise SystemExit("Menu text may not contain ; \" or \\: %r" % text)
    return ("BEGIN:VCARD\\nVERSION:3.0\\nN;CHARSET=utf-8:%s\\nORG:%s\\n"
            "PHOTO;ENCODING=b:%s\\nEND:VCARD" % (title, subtitle, b64("icons/%s.png" % icon)))


version = re.search(r'^VERSION = "(\d+)\.(\d+)"', (here / "anydl.py").read_text(), re.M)
source = (here / "AnyDL.cherri.in").read_text()
source = source.replace("__SCRIPT_ZIP_B64__", script_zip_b64())
source = source.replace("__WELCOME_B64__", b64("welcome.html"))
source = source.replace("__VERSION_NUM__", str(int(version.group(1)) * 1000 + int(version.group(2))))
source = source.replace("__VERSION__", "%s.%s" % version.groups())
source = merge_rows(source)
source = re.sub(r"@@CARD\(([^|)]*)\|([^|)]*)\|([\w-]+)\)@@", card, source)
code = "\n".join(line for line in source.splitlines() if not line.lstrip().startswith("//"))
leftover = re.findall(r"__[A-Z_]+__|@@CARD", code)
if leftover:
    raise SystemExit("Not filled in: %s" % sorted(set(leftover)))
(here / "AnyDL.cherri").write_text(source)
print("Wrote AnyDL.cherri (%d bytes), version %s.%s" % ((len(source),) + version.groups()))
