"""Static checks on the shortcut source (AnyDL.cherri.in) and its build.

Shortcuts gives no error for a menu choice that matches nothing or a view
nobody draws: the shortcut just ends. These tests catch those mistakes.
"""
import pathlib
import re
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent
source = (root / "AnyDL.cherri.in").read_text(encoding="utf-8")
code = "\n".join(line for line in source.splitlines() if not line.lstrip().startswith(("//", "/*", "*")))
cards = re.findall(r"@@CARD\(([^|)]*)\|([^|)]*)\|([\w-]+)\)@@", code)


def test_build_fills_everything(tmp_path):
    result = subprocess.run([sys.executable, str(root / "build.py")], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr + result.stdout
    built = (root / "AnyDL.cherri").read_text(encoding="utf-8")
    lines = [l for l in built.splitlines() if not l.lstrip().startswith("//")]
    assert not re.search(r"__[A-Z_]+__|@@CARD", "\n".join(lines))
    version = re.search(r'^VERSION = "([\d.]+)"', (root / "anydl.py").read_text(), re.M).group(1)
    assert version in built


def test_version_matches_changelog():
    version = re.search(r'^VERSION = "([\d.]+)"', (root / "anydl.py").read_text(), re.M).group(1)
    top = re.search(r"^## (\S+)", (root / "CHANGELOG.md").read_text(), re.M).group(1)
    assert top == version


def test_every_menu_icon_exists():
    assert cards
    missing = sorted({icon for _, _, icon in cards if not (root / "icons" / (icon + ".png")).exists()})
    assert not missing


def test_constants_are_unique_and_do_not_clash_with_variables():
    consts = re.findall(r"^\s*const (\w+)\s*=", code, re.M)
    duplicates = sorted({c for c in consts if consts.count(c) > 1})
    assert not duplicates, duplicates
    variables = set(re.findall(r"@(\w+)", code))
    assert not (set(consts) & variables), sorted(set(consts) & variables)


def test_variables_are_set_before_they_are_read():
    assigned = set(re.findall(r"@(\w+)\s*(?:=|\+=|:)", code))
    assigned |= set(re.findall(r"for (\w+) in", code))           # loop variables
    used = set(re.findall(r"@(\w+)", code))
    builtins = {"input", "CARD"}
    assert not (used - assigned - builtins), sorted(used - assigned - builtins)


def blocks():
    """Each view's code, keyed by view name."""
    found = {}
    starts = [(m.start(), m.group(1)) for m in re.finditer(r'^    if @view == "([\w-]+)" \{', code, re.M)]
    for i, (start, name) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(code)
        found[name] = found.get(name, "") + code[start:end]
    return found


def test_every_view_has_a_screen():
    targets = set(re.findall(r'@view = "([\w-]+)"', code))
    assert targets - set(blocks()) == set()


def test_every_menu_choice_matches_a_row():
    for view, text in blocks().items():
        rows = {title.strip() for title, _, _ in re.findall(r"@@CARD\(([^|)]*)\|([^|)]*)\|([\w-]+)\)@@", text)}
        rows |= set(re.findall(r'"([^"{}]+)"', " ".join(re.findall(r"list\(([^)]*)\)", text))))
        rows |= set(re.findall(r'\+= "([^"@{]+)"', text))
        if not rows:
            continue
        checked = set(re.findall(r'@menuPick == "([^"]+)"', text))
        unknown = sorted(c for c in checked if c not in rows)
        assert not unknown, (view, unknown)


def test_menus_stay_short():
    for name, text in re.findall(r"@(\w+Items): array(.*?)setName", code, re.S):
        branches = re.split(r"\} else \{", text)
        for branch in branches:
            rows = len(re.findall(r"@%s \+=" % name, branch))
            assert rows <= 7, (name, rows)


def test_menu_text_is_safe_for_vcards():
    for title, subtitle, _ in cards:
        for text in (title, subtitle):
            assert not set(';"\\') & set(text), text


def test_script_statuses_are_all_handled():
    script = (root / "anydl.py").read_text()
    statuses = set(re.findall(r'status\("([A-Z]+)"', script)) | set(re.findall(r'finish_status = "([A-Z]+)"', script))
    statuses |= set(re.findall(r'return "([A-Z]{2,})"', script))
    handled = set(re.findall(r'[=!]= "([A-Z]{2,})"', code))
    assert statuses, "no statuses found in anydl.py"
    assert not (statuses - handled - {"VIEW", "FILES"}), sorted(statuses - handled)


def test_video_sizes_use_the_multiplication_sign():
    sizes = re.findall(r'encodeVideo\w*\([^)]*"([^"]*\d+[x×]\d+)"', code)
    sizes += re.findall(r'"WFMediaSize": "([^"]+)"', code)
    assert sizes and all("x" not in size for size in sizes), sizes


def test_a_stopped_download_can_be_continued_from_the_menu():
    home = blocks()["home"]
    assert "@@CARD(Continue download|{@resume}|resume)@@" in home
    assert '"resume\\n{@settings}"' in home
    assert "matchText('resume=[^\\n]*', \"{@state}\")" in code
    assert "@resumeStop = @resume" in home


def test_the_playlist_result_offers_continue():
    second_half = code[code.index('if @input contains "anydl-return"'):code.index("const welcomeText")]
    saved = second_half[second_half.index('if @status == "SAVED"'):]
    assert 'item "Continue download":' in saved
    assert saved.index('item "Continue download":') < saved.index('item "Open in Files":')


def test_no_text_is_checked_for_having_a_value():
    """iOS counts an empty text ("") as a value, so `if @x` / `if !@x` on a
    variable that holds text is always true / false. Such variables are
    compared with a word instead ("none")."""
    checked = set(re.findall(r"if !?@(\w+) \{", code))
    texty = set(re.findall(r'@(\w+) = "', code))           # "..." or "{...}" text
    # Checked straight after a match action, which gives nothing when there
    # is no match; the text is only its fallback, set inside that check.
    fine = {"librarySummary"}
    assert not (checked & texty) - fine, sorted((checked & texty) - fine)


def test_cancel_never_clears_downloads():
    storage = blocks()["storage"]
    assert '@clearWhat = "none"' in storage
    assert 'if @clearWhat != "none" {' in storage


def startup():
    return code[code.index("const startupOutput"):code.index("repeat round")]


def test_startup_asks_a_shell_once():
    start = startup()
    # one background command makes the folders and prints settings and state
    calls = re.findall(r"aShellOutput\(\"([^\"]+)\", \"close\"", start)
    assert len(calls) == 1
    for folder in ("Videos", "Audio", "Photos", "Files", "Playlists", "Edited"):
        assert "$HOME/Documents/AnyDL/%s" % folder in calls[0]
    assert "cat $SHORTCUTS/anydl_settings.txt" in calls[0] and "cat $SHORTCUTS/anydl_state.txt" in calls[0]
    # the two plain reads are only the fallback
    fallback = start[start.index('if @state !contains "home=" {'):]
    assert fallback.index('aShellGet("anydl_settings.txt"') < fallback.index("}")
    # the old iCloud welcome flag is only read until the settings say so
    assert start.index('if @state !contains "welcomed=yes"') < start.index('getFile("AnyDL/welcome.txt"')


def test_the_script_is_only_unpacked_when_a_shell_needs_it():
    assert 'if @state !contains "script=__VERSION__" {' in code
    assert "extractArchive(scriptZip)" in code
    puts = re.findall(r"aShellPut\((@?scriptFile)", code)
    assert puts and set(puts) == {"@scriptFile"}
    assert code.count("if @scriptFile {") == len(puts)


def test_reset_runs_in_the_background_and_asks_first():
    storage = blocks()["settings"]
    assert '@resetWhat = "none"' in storage and 'if @resetWhat != "none" {' in storage
    for command in ("rm -rf $HOME/Documents/AnyDL", "rm -f $SHORTCUTS/anydl*"):
        assert 'aShellRun("%s", "close", false)' % command in storage


def test_settings_are_saved_with_every_key():
    saves = re.findall(r'@settings = "(quality=[^"]+)"', code)
    assert len(saves) >= 2 and len(set(saves)) == 1      # one form everywhere
    keys = [part.split("=")[0] for part in saves[0].split("\\n")]
    for key in ("quality", "after", "edits", "updateseen", "resumestop", "welcomed"):
        assert key in keys


def test_menu_rows_are_merged_without_losing_any():
    subprocess.run([sys.executable, str(root / "build.py")], check=True, capture_output=True)
    built = (root / "AnyDL.cherri").read_text(encoding="utf-8")
    titles_in = [title.strip() for title, _, _ in cards]
    titles_out = re.findall(r"N;CHARSET=utf-8:([^\\]+)\\n", built)
    assert titles_out == titles_in                       # every row, same order
    lines = len(re.findall(r'\+= "BEGIN:VCARD', built))
    assert lines < len(cards) / 3                         # far fewer actions


def test_allow_everything_covers_each_kind_of_question():
    step = blocks()["permissions"]
    for action in ('aShellRun("echo AnyDL", "close", false)', "aShellPut(allowFile, true)",
                   "aShellGet(", "downloadURL(", "showNotification(", "getLatestPhotos(",
                   "aShellPut(allowPhotoCopy, true)"):
        assert action in step, action
    for switch in ("Allow Sharing Large Amounts of Data", "Allow Deleting Without Confirmation",
                   "Paste from Other Apps"):
        assert switch in step, switch
    assert "rm -f $SHORTCUTS/anydl_permission" in step               # test copies are removed


def test_every_text_fits_on_an_iphone():
    """Measured on an iPhone: longer text is cut off with "…"."""
    items = re.findall(r'item "([^"]+)":', code)
    assert all(len(i) <= 27 for i in items), [i for i in items if len(i) > 27]
    assert all(len(t) <= 22 for t, _, _ in cards), [t for t, _, _ in cards if len(t) > 22]
    # a {variable} in a subtitle is counted as 10 characters
    shown = lambda st: re.sub(r"\{[^}]+\}", "x" * 10, st.replace("__VERSION__", "3.16"))
    long = [st for _, st, _ in cards if len(shown(st)) > 37]
    assert not long, long
    rows = [x for l in re.findall(r"list\(([^)]*)\)", code) for x in re.findall(r'"([^"]+)"', l)]
    assert all(len(r) <= 30 for r in rows), [r for r in rows if len(r) > 30]


def test_reset_is_in_settings():
    settings = blocks()["settings"]
    assert "@@CARD(Reset AnyDL|" in settings and 'if @setting == "Reset AnyDL" {' in settings
    assert "Reset AnyDL" not in blocks()["storage"]
    assert 'if @setting == "After download" {' in blocks()["settings-downloads"]
