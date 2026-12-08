#!/usr/bin/env python3
"""Voice consent ledger (配音授权台账): record who allowed which voice for what, voice a script with those roles,
and write a ledger you can hand over later.

  python3 scripts/voice_ledger.py selftest
  python3 scripts/voice_ledger.py template -o ledger_in
  python3 scripts/voice_ledger.py check SCRIPT --consent CONSENT [--on YYYY-MM-DD]
  python3 scripts/voice_ledger.py build SCRIPT --consent CONSENT -o OUT [--on YYYY-MM-DD] [--dry-run]
  python3 scripts/voice_ledger.py verify OUT

SCRIPT: one line per sentence, `[角色] 台词` (lines starting with # are comments).
CONSENT (UTF-8), one role per line, fields separated by |:
  角色 | 音色（账号里的角色名称，或 id:角色ID） | 声音所有人 | 授权依据 | 用途范围 | 有效期至(YYYY-MM-DD 或 长期) | 凭证文件名
check refuses a script when a role has no consent line, a field is empty, the date is malformed or already past
(--on sets the day to check against; default today); it only warns when the evidence file is not found next to the
consent list. build voices every line with the role's voice and writes OUT/audio/<角色>.wav (all lines of that role),
OUT/mix.wav, OUT/ledger.csv (line, role, voice, owner, basis, scope, until, evidence, characters, sha256 of the final
files), OUT/consent_summary.md, OUT/ai_label.txt and OUT/info.json. verify recomputes the SHA-256 of the files and reports
any that changed since build. This is a record-keeping aid, not legal advice and not a licence check: it cannot tell
whether a consent is genuine. Python 3.9+ standard library only. MIT licence.
"""
import argparse, array, csv, datetime, hashlib, json, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FIELDS = ["角色", "音色", "声音所有人", "授权依据", "用途范围", "有效期至", "凭证文件"]
SCRIPT_EX = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "script.txt"), encoding="utf-8").read() \
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "script.txt")) else "[旁白] 示例台词。\n"
CONSENT_EX = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "consent.txt"), encoding="utf-8").read() \
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "consent.txt")) else ""
AI_LABEL = "本内容中的声音由 AI 合成生成。"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def parse_script(path):
    out, errors = [], []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        m = re.match(r"^\[([^\]]+)\]\s*(.+)$", ln)
        if not m:
            errors.append("第 %d 行不是「[角色] 台词」格式" % no)
            continue
        out.append((no, m.group(1).strip(), m.group(2).strip()))
    if errors:
        raise K.KitError("台词文件有问题：\n  " + "\n  ".join(errors))
    if not out:
        raise K.KitError("台词文件是空的：每行写「[角色] 台词」")
    return out


def parse_consent(path):
    roles, errors = {}, []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        parts = [p.strip() for p in ln.split("|")]
        if len(parts) != len(FIELDS):
            errors.append("第 %d 行要有 %d 个字段（用 | 分隔），现在是 %d 个" % (no, len(FIELDS), len(parts)))
            continue
        rec = dict(zip(FIELDS, parts))
        empty = [k for k in FIELDS if not rec[k]]
        if empty:
            errors.append("第 %d 行（%s）有空字段：%s；没有凭证文件就写「无」" % (no, rec["角色"] or "?", "、".join(empty)))
            continue
        if rec["角色"] in roles:
            errors.append("第 %d 行：角色 %s 重复" % (no, rec["角色"]))
            continue
        rec["_dir"] = os.path.dirname(os.path.abspath(path))
        roles[rec["角色"]] = rec
    if errors:
        raise K.KitError("授权清单有问题：\n  " + "\n  ".join(errors))
    if not roles:
        raise K.KitError("授权清单是空的：每个角色写一行，字段见 template 生成的文件")
    return roles


def today(on):
    if on:
        try:
            return datetime.date.fromisoformat(on)
        except ValueError:
            raise K.KitError("--on 要写成 YYYY-MM-DD")
    return datetime.date.today()


def problems(lines, roles, day):
    errs, warns = [], []
    for r in sorted({r for _, r, _ in lines}):
        if r not in roles:
            errs.append("角色「%s」在授权清单里没有记录，先补一行授权再配音" % r)
    for name, rec in roles.items():
        u = rec["有效期至"]
        if u != "长期":
            try:
                d = datetime.date.fromisoformat(u)
                if d < day:
                    errs.append("角色「%s」的授权在 %s 已到期（检查日 %s）" % (name, u, day))
            except ValueError:
                errs.append("角色「%s」的有效期「%s」要写 YYYY-MM-DD 或 长期" % (name, u))
        ev = rec["凭证文件"]
        if ev != "无" and not os.path.exists(os.path.join(rec["_dir"], ev)):
            warns.append("角色「%s」的凭证文件 %s 不在授权清单旁边，台账只记录文件名，请自己确认它存在" % (name, ev))
        if rec["授权依据"] != "本人" and ev == "无":
            warns.append("角色「%s」的授权依据是「%s」但凭证文件写了「无」，建议留存书面授权" % (name, rec["授权依据"]))
    return errs, warns


def cmd_template(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8").write(SCRIPT_EX)
    open(os.path.join(a.output, "consent.txt"), "w", encoding="utf-8").write(CONSENT_EX)
    print("已写入 %s/script.txt 和 %s/consent.txt：把角色、音色和授权信息换成你自己的" % (a.output, a.output))
    return 0


def cmd_check(a):
    lines, roles = parse_script(a.script), parse_consent(a.consent)
    errs, warns = problems(lines, roles, today(a.on))
    used = sorted({r for _, r, _ in lines})
    print("%d 句台词，%d 个角色（%s），授权清单 %d 行" % (len(lines), len(used), "、".join(used), len(roles)))
    for w in warns:
        print("  提醒：" + w)
    for e in errs:
        print("  错误：" + e)
    if errs:
        print("检查未通过：%d 个错误，build 会拒绝运行" % len(errs))
        return 1
    print("检查通过：每个角色都有未过期的授权记录%s" % ("（有 %d 条提醒）" % len(warns) if warns else ""))
    return 0


def voice_of(rec):
    v = rec["音色"]
    if v.startswith("id:"):
        return K.voice_args(None, v[3:])
    return K.voice_args(v, None)


def cmd_build(a):
    lines, roles = parse_script(a.script), parse_consent(a.consent)
    errs, warns = problems(lines, roles, today(a.on))
    if errs:
        raise K.KitError("授权检查未通过，没有配音：\n  " + "\n  ".join(errs))
    K.require_key(a.dry_run)
    cache = os.path.join(a.output, "cache")
    adir = os.path.join(a.output, "audio")
    os.makedirs(adir, exist_ok=True)
    per, mix, rows = {}, array.array("h"), []
    used = []
    for no, role, text in lines:
        rec = roles[role]
        vargs = ["--dry-run"] if a.dry_run else voice_of(rec)
        wav = K.generate(text, vargs, cache, a.dry_run, label="%s：%s" % (role, text[:14]))
        per.setdefault(role, array.array("h")).extend(wav)
        per[role].extend(K.silence(0.25))
        mix.extend(wav)
        mix.extend(K.silence(a.gap))
        if role not in used:
            used.append(role)
        rows.append((no, role, text))
    files = {}
    for role in used:
        p = os.path.join(adir, re.sub(r"[^\w\u4e00-\u9fff-]+", "_", role) + ".wav")
        K.write_wav(p, K.normalize(per[role], -1.0))
        files[role] = p
    K.write_wav(os.path.join(a.output, "mix.wav"), K.normalize(mix, -1.0))
    with open(os.path.join(a.output, "ledger.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["行号", "角色", "音色", "声音所有人", "授权依据", "用途范围", "有效期至", "凭证文件", "字数", "该角色音轨SHA256"])
        for no, role, text in rows:
            rec = roles[role]
            w.writerow([no, role, rec["音色"], rec["声音所有人"], rec["授权依据"], rec["用途范围"], rec["有效期至"], rec["凭证文件"],
                        len(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", text)), sha(files[role])])
    summ = ["# 授权摘要", "", "| 角色 | 声音所有人 | 授权依据 | 用途范围 | 有效期至 | 凭证文件 | 句数 |", "|---|---|---|---|---|---|---|"]
    for role in used:
        r = roles[role]
        summ.append("| %s | %s | %s | %s | %s | %s | %d |" % (role, r["声音所有人"], r["授权依据"], r["用途范围"], r["有效期至"], r["凭证文件"],
                                                          sum(1 for _, x, _ in rows if x == role)))
    summ += ["", "用途范围以上表为准；超出范围使用前请重新取得授权。台账只记录你填写的内容，不核验授权真伪。"]
    if a.dry_run:
        summ += ["", "dry-run：音频是占位提示音，没有调用接口。"]
    open(os.path.join(a.output, "consent_summary.md"), "w", encoding="utf-8").write("\n".join(summ) + "\n")
    open(os.path.join(a.output, "ai_label.txt"), "w", encoding="utf-8").write(
        AI_LABEL + "\n（发布时按平台要求在标题、简介或画面中标注，具体写法以平台规则为准。）\n")
    json.dump({"version": VERSION, "built": datetime.datetime.now().isoformat(timespec="seconds"), "checked_on": str(today(a.on)),
               "lines": len(rows), "roles": used, "dry_run": a.dry_run, "files": {os.path.relpath(p, a.output): sha(p) for p in files.values()}
               | {"mix.wav": sha(os.path.join(a.output, "mix.wav"))}},
              open(os.path.join(a.output, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for w_ in warns:
        print("提醒：" + w_)
    print("%d 句、%d 个角色 → %s/audio/*.wav + mix.wav + ledger.csv + consent_summary.md + ai_label.txt%s" % (
        len(rows), len(used), a.output, "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_verify(a):
    info = json.load(open(os.path.join(a.output, "info.json"), encoding="utf-8"))
    bad = 0
    for rel, h in info["files"].items():
        p = os.path.join(a.output, rel)
        if not os.path.exists(p):
            print("  缺少：" + rel)
            bad += 1
        elif sha(p) != h:
            print("  已被改动：" + rel)
            bad += 1
    if bad:
        print("核对未通过：%d 个文件与 build 时不一致，台账里的 SHA256 需要重新 build" % bad)
        return 1
    print("核对通过：%d 个音频文件与 build 时一致" % len(info["files"]))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    open(d + "/s.txt", "w", encoding="utf-8").write("[甲] 你好。\n[乙] 再见。\n")
    open(d + "/c.txt", "w", encoding="utf-8").write("甲 | 甲音 | 本人 | 本人 | 自用 | 长期 | 无\n乙 | id:X1 | 李四 | 书面授权 | 试用 | 2026-01-01 | a.pdf\n")
    lines, roles = parse_script(d + "/s.txt"), parse_consent(d + "/c.txt")
    errs, warns = problems(lines, roles, datetime.date(2026, 6, 1))
    assert len(errs) == 1 and "到期" in errs[0] and len(warns) == 1
    errs2, _ = problems(lines, roles, datetime.date(2025, 6, 1))
    assert not errs2
    errs3, _ = problems([(1, "丙", "x")], roles, datetime.date(2025, 6, 1))
    assert "没有记录" in errs3[0]

    class A:
        pass
    x = A()
    x.script, x.consent, x.output, x.on, x.dry_run, x.gap = d + "/s.txt", d + "/c.txt", d + "/o", "2025-06-01", True, 0.4
    cmd_build(x)
    y = A()
    y.output = d + "/o"
    assert cmd_verify(y) == 0
    open(d + "/o/mix.wav", "ab").write(b"x")
    assert cmd_verify(y) == 1
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_ledger.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("template"); t.add_argument("-o", "--output", default="ledger_in"); t.set_defaults(fn=cmd_template)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("script")
        c.add_argument("--consent", required=True)
        c.add_argument("--on", help="check against this date, YYYY-MM-DD (default today)")
        if name == "build":
            c.add_argument("-o", "--output", default="ledger_out")
            c.add_argument("--gap", type=float, default=0.4)
            c.add_argument("--dry-run", action="store_true")
        c.set_defaults(fn=cmd_check if name == "check" else cmd_build)
    v = s.add_parser("verify"); v.add_argument("output"); v.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
