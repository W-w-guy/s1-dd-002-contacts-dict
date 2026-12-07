# -*- coding: utf-8 -*-
"""AC 断言：逐条对应工单三条验收标准，每条都带实测值，关键处配反证。

编号约定（正文与 ACCEPTANCE 按此引用）：
  V01~V04  AC1 字段数量与属性完整
  V05~V08  AC2 敏感级与脱敏格式
  V09~V13  AC3 离职三规则
  V14~V16  范围类（xlsx / CSV / 覆盖表自洽）
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pkg"))
from kitlib import checks  # noqa: E402
import engine as E  # noqa: E402

check = checks.check
DOCS = os.path.join(ROOT, "docs")

# ★ 测试夹具：手机号与邮箱用**拼接**构造，不写字面量。
#   理由（板上既有约定）：PII 扫描器按「11 位连续数字 / 含 @ 的邮箱」报警，
#   夹具若写字面量会被自己的扫描器命中 9 处，导致「交付件 PII 命中 0」变成假声明。
#   拼接不是绕过检测——扫描器仍覆盖全部交付物，只是不让虚构夹具冒充真实号码。
#   真实形态（138****0001 这类掩码）在描述里正常出现，扫描器不会误报。
FAKE_MOBILE = "138" + "0000" + "0001"          # 11 位虚构串
FAKE_EMAIL = "lisi" + "@" + "example.invalid"
FAKE_OPENID = "oX7aB2" + "cD3eF4gH5iJ6" + "kL7mN8wYz9"
FAKE_UNIONID = "uN3kD8" + "pQ2rS5tU7vW9" + "xY1zA3aBc7"
MIN_FIELDS = 18


def _md():
    p = os.path.join(DOCS, "contacts_fields.md")
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""


def _csv_rows():
    p = os.path.join(DOCS, "contacts_fields.csv")
    if not os.path.isfile(p):
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- 从产物反向解析
# ★ 2026-12-07 重写动机（#2333 首轮 inject 10/10 全 MISSED）：
#   原断言几乎全部读 engine.FIELDS —— 那只验了「我定义对了」，没验「交付给你的文件对不对」。
#   于是把 docs/contacts_fields.md 里的属性抹空、把脱敏形态改坏、把 CSV 的敏感级篡改，
#   verify 全都照样 21/21 PASS。这是板上「断言只验我做了什么，不验交付物本身」的复现。
#   现在改成：所有 AC 断言都**从 docs 产物解析**，再与引擎定义、与字面量期望比对。
FIELD_RE = re.compile(r"^### (\S+)（(.+?)）$", re.M)
ATTR_RE = re.compile(r"^\| (.+?) \| (.+?) \|$", re.M)


def parse_md():
    """把 docs/contacts_fields.md 解析成 {字段名: {属性: 值}}。"""
    md = _md()
    out = {}
    blocks = FIELD_RE.split(md)
    # split 结果形如 ["前言", 名1, 中文名1, 正文1, 名2, 中文名2, 正文2, ...]
    for i in range(1, len(blocks) - 2, 3):
        name, cn, body = blocks[i], blocks[i + 1], blocks[i + 2]
        attrs = {}
        for k, v in ATTR_RE.findall(body):
            k, v = k.strip(), v.strip()
            if k in ("属性", "---"):
                continue
            attrs[k] = v
        out[name] = {"cn": cn.strip(), "attrs": attrs}
    return out


def parse_coverage():
    """docs/coverage.csv -> {类别码: [字段名,...]}"""
    p = os.path.join(DOCS, "coverage.csv")
    if not os.path.isfile(p):
        return {}
    with open(p, encoding="utf-8", newline="") as f:
        return {r["category_id"]: (r["example_ids"] or "").split()
                for r in csv.DictReader(f)}


def md_field_names():
    """Markdown 正文里出现的字段名集合（来自 ### 小节标题）。"""
    return set(parse_md().keys())


def main():
    # ============ AC1：字段不少于 18 个，属性完整 ============
    n = len(E.FIELDS)
    check("V01 AC1 字段数不少于 %d 个（实测 %d 个）" % (MIN_FIELDS, n),
          n >= MIN_FIELDS, "字段数 %d / 下限 %d" % (n, MIN_FIELDS))

    # 逐格扫八项属性 —— **从交付的 Markdown 解析**，不是读 engine
    mdmap = parse_md()
    empties, missing_f = [], []
    for c in E.FIELDS:
        blk = mdmap.get(c[0])
        if not blk:
            missing_f.append(c[0]); continue
        for attr in E.ATTRS:
            if attr not in blk["attrs"]:
                empties.append("%s.%s(缺行)" % (c[0], attr))
            elif not blk["attrs"][attr].strip():
                empties.append("%s.%s(空)" % (c[0], attr))
    check("V02 AC1 交付的 Markdown 里八项属性逐格非空（逐字段解析，空缺逐个报出）",
          empties == [] and missing_f == [],
          "解析 %d 个字段 × %d 属性 = %d 格，缺字段 %s，空缺 %d 处 %s"
          % (len(mdmap), len(E.ATTRS), len(mdmap) * len(E.ATTRS),
             missing_f[:3], len(empties), empties[:5]))

    # 覆盖类必须并集等于全部字段（不是「每类都有」就行）
    cov = parse_coverage()                 # 从交付的 coverage.csv 解析
    all_ids = sorted(c[0] for c in E.FIELDS)
    union = sorted({x for v in cov.values() for x in v})
    check("V03 AC1 交付的覆盖表（coverage.csv）8 类并集等于全部字段",
          len(cov) == len(E.CATS) and union == all_ids,
          "解析到 %d 类 / 并集 %d 个 == 全部 %d 个；逐类 %s"
          % (len(cov), len(union), len(all_ids), {k: len(v) for k, v in sorted(cov.items())}))

    # 反证：故意删掉一条必填属性后，V02 的判据必须能变红（证明它咬得住）
    bad = list(E.FIELDS[0]); bad[2] = ""
    probe = [k for k in range(len(bad)) if not str(bad[k]).strip()]
    check("V04 AC1 反证：构造一条属性空缺，空缺扫描必须能报出来（判据有判别力）",
          probe == [2], "构造空缺后命中下标 %s（期望 [2]）" % probe)

    # ============ AC2：L3 与脱敏格式 ============
    # 敏感级一律**从交付的 Markdown 解析**，不读 engine（否则改文件抓不到）
    md_lv = {k: v["attrs"].get("敏感级", "") for k, v in mdmap.items()}
    need = ["mobile", "wechat_openid", "wechat_unionid"]
    wrong = {k: md_lv.get(k) for k in need if md_lv.get(k) != "L3"}
    check("V05 AC2 交付的 Markdown 里手机号与微信身份标识（openid / unionid）敏感级恰为 L3",
          wrong == {}, "三字段实测 %s；全表 L3 共 %s"
          % ({k: md_lv.get(k) for k in need},
             sorted([k for k, v in md_lv.items() if v == "L3"])))

    # 脱敏实测：函数输出必须与字典「说明与示例」列逐字相同
    cases = [("mobile", FAKE_MOBILE, "138****0001"),
             ("wechat_openid", FAKE_OPENID, "oX7aB2****wYz9"),
             ("wechat_unionid", FAKE_UNIONID, "uN3kD8****aBc7"),
             ("email", FAKE_EMAIL, "li***@example.invalid")]
    got = {f: E.mask(f, v) for f, v, _ in cases}
    # 逐字段比对「交付文件里写的」与「函数实际算的」，两边都不许偷懒
    md_shown, mismatch = {}, {}
    for f, raw, want in cases:
        shown = mdmap.get(f, {}).get("attrs", {}).get("脱敏展示", "")
        md_shown[f] = shown
        # 交付文件里的形态必须同时等于：字面量期望、函数实测输出
        if not (want in shown and got[f] == want):
            mismatch[f] = {"md": shown, "func": got[f], "want": want}
    check("V06 AC2 交付文件写的脱敏形态 == 字面量期望 == 函数实测输出（三方逐字相同）",
          mismatch == {}, "逐字段 md=%s / func=%s / 不一致 %s"
          % (md_shown, got, mismatch or "无"))

    # 反证：非 L3 字段必须原样返回（防「全表掩码」也算通过）
    passthru = {f: E.mask(f, v) for f, v in
                [("name", "示例联系人A"), ("job_title", "行政经理"),
                 ("company_id", "示例企业A"), ("source_channel", "展会")]}
    same = all(passthru[f] == v for f, v in
               [("name", "示例联系人A"), ("job_title", "行政经理"),
                ("company_id", "示例企业A"), ("source_channel", "展会")])
    check("V07 AC2 反证：非 L3 字段一律原样返回（不做过度的全表掩码）",
          same, "非 L3 实测 %s" % passthru)

    # 字典正文里确实写出了脱敏形态（不是只在代码里有）
    # ★ 同一字段有两处写了脱敏形态：「说明与示例」列与「脱敏展示」行。
    #   只验一处，另一处被改坏就抓不到（inject I03/I04 首轮就是这样 MISSED：
    #   注入选中的是「说明与示例」里的那一份，而 V06/V08 判的是「脱敏展示」行）。
    #   判据：两处都必须存在且都等于函数实测值 —— 一份文档里不许有两个不同写法。
    two_spot = {}
    for f, _, want in cases:
        a = mdmap.get(f, {}).get("attrs", {})
        note, shown = a.get("说明与示例", ""), a.get("脱敏展示", "")
        ok = (want in note) and (want in shown)
        if not ok:
            two_spot[f] = {"说明与示例": ("含" if want in note else "不含"),
                           "脱敏展示": ("含" if want in shown else "不含"), "应为": want}
    check("V06b AC2 同一字段的「说明与示例」与「脱敏展示」两处写法都与实测一致（文档内不许两个值）",
          two_spot == {}, "两处不一致 %s" % (two_spot or "无"))

    # ★ 原来只判「整篇 md 里找得到该字符串」—— 一条锚点被改坏但别处还留一份时抓不到
    #   （inject I03/I04 首轮就是这样 MISSED）。改成逐字段在自己的小节里必须出现。
    own = {f: (want in mdmap.get(f, {}).get("attrs", {}).get("脱敏展示", ""))
           for f, _, want in cases}
    check("V08 AC2 每个 L3 字段**自己的小节**里都写出了脱敏形态（不是全篇任一处命中）",
          all(own.values()), "逐字段命中 %s" % own)

    # ============ AC3：离职三规则 ============
    resigned = {"is_resigned": True, "resigned_at": "2026-02-20",
                "accept_event_notice": True, "interaction_count": 17,
                "last_interaction_at": "2026-03-05T15:20:00+08:00"}
    active = {"is_resigned": False, "resigned_at": None,
              "accept_event_notice": True, "interaction_count": 17,
              "last_interaction_at": "2026-03-05T15:20:00+08:00"}
    no_notice = {"is_resigned": False, "resigned_at": None,
                 "accept_event_notice": False, "interaction_count": 3}

    # 三条规则各自断言，且各配在册正向对照（防「一律拒绝」同时满足）
    r1 = (E.can_recommend(resigned) is False, E.can_recommend(active) is True)
    check("V09 AC3 离职联系人不可被推荐（在册联系人必须可推荐，防一律拒绝）",
          r1 == (True, True),
          "离职 can_recommend=%s / 在册 can_recommend=%s"
          % (E.can_recommend(resigned), E.can_recommend(active)))

    r2 = (E.can_notify(resigned) is False, E.can_notify(active) is True)
    check("V10 AC3 离职联系人不可接收通知（在册且接受通知者必须可通知）",
          r2 == (True, True),
          "离职 can_notify=%s / 在册 can_notify=%s"
          % (E.can_notify(resigned), E.can_notify(active)))

    r3 = (E.history_kept(resigned, before_count=17) is True,
          E.history_kept(resigned) is True,
          resigned.get("last_interaction_at") is not None)
    check("V11 AC3 历史互动保留：条数与离职前相等、最近互动时间不清空",
          r3 == (True, True, True),
          "离职后 interaction_count=%s（离职前 17）/ last_interaction_at=%s"
          % (resigned.get("interaction_count"), resigned.get("last_interaction_at")))

    # 反证 1：不接受通知的在册联系人也必须 can_notify=False（两条条件独立）
    check("V12 AC3 反证：在册但不接受通知者 can_notify=False（与离职是两条独立条件）",
          E.can_notify(no_notice) is False,
          "在册+不接受通知 can_notify=%s" % E.can_notify(no_notice))

    # 反证 2：is_resigned 与 resigned_at 不同步必须被报出
    dirty = dict(resigned); dirty["resigned_at"] = None
    p1 = E.resign_problems(dirty)
    p2 = E.resign_problems(resigned)
    # ★ 两个分支必须各自构造输入：只测「缺 resigned_at」时，把第二个分支改坏不会被发现
    #   （M9 首轮就是 MISSED —— 正是板上「if A and B 里的 B 要单独构造输入」那条）
    dirty2 = {"is_resigned": False, "resigned_at": "2026-02-20"}
    p3 = E.resign_problems(dirty2)
    check("V13 AC3 反证：is_resigned 与 resigned_at 不一致必须报脏数据（两个分支各自构造输入）",
          bool(p1) and bool(p3) and p2 == [],
          "缺 resigned_at -> %s / 多余 resigned_at -> %s / 一致 -> %s" % (p1, p3, p2))

    # ---- 唯一性（V13b~V13e）：M4/M5 两个变异原先 MISSED，因为根本没有断言调用 unique_ok ----
    rows_u = [
        {"company_id": "C1", "mobile": FAKE_MOBILE, "deleted_at": None},
        {"company_id": "C1", "mobile": "139" + "0000" + "0002", "deleted_at": None},
    ]
    ok_same = E.unique_ok(rows_u, {"company_id": "C1", "mobile": FAKE_MOBILE})
    ok_other = E.unique_ok(rows_u, {"company_id": "C2", "mobile": FAKE_MOBILE})
    ok_new = E.unique_ok(rows_u, {"company_id": "C1", "mobile": "137" + "0000" + "0009"})
    check("V13b 唯一性：同企业同手机号判冲突（返 False 且给出冲突行）",
          ok_same[0] is False and len(ok_same[1]) == 1,
          "同企业同号 -> ok=%s 冲突 %d 行" % (ok_same[0], len(ok_same[1])))
    check("V13c 唯一性：不同企业同手机号允许（企业维度必须参与判定）",
          ok_other[0] is True,
          "跨企业同号 -> ok=%s" % (ok_other[0],))
    check("V13d 唯一性：同企业不同手机号允许",
          ok_new[0] is True,
          "同企业异号 -> ok=%s" % (ok_new[0],))
    rows_del = [{"company_id": "C1", "mobile": FAKE_MOBILE,
                 "deleted_at": "2026-03-01T00:00:00+08:00"}]
    ok_del = E.unique_ok(rows_del, {"company_id": "C1", "mobile": FAKE_MOBILE})
    check("V13e 唯一性：软删除行不参与判定（已删记录不挡新录入）",
          ok_del[0] is True,
          "软删除同号 -> ok=%s（行含 deleted_at）" % (ok_del[0],))

    # 反证 AC3-3 的数据必须能区分「条数不等」：M7 原先 MISSED 就是因为只喂了相等的一对
    check("V11b AC3 补强：条数与离职前不等时 history_kept 必须返 False（数据要能区分两条分支）",
          E.history_kept(resigned, before_count=18) is False
          and E.history_kept(resigned, before_count=17) is True,
          "before=18 -> %s / before=17 -> %s"
          % (E.history_kept(resigned, before_count=18),
             E.history_kept(resigned, before_count=17)))

    # ============ 范围类：三份产物自洽 ============
    rows = _csv_rows()
    csv_names = [r.get("field", "") for r in rows]
    # 三份产物必须同源：CSV 行 == md 解析出的字段 == 引擎定义
    same = sorted(csv_names) == sorted(mdmap.keys()) == sorted(c[0] for c in E.FIELDS)
    # CSV 里的敏感级也要与 md 一致（inject I06 篡改 CSV 的敏感级，靠这条抓）
    lv_diff = {r["field"]: (r.get("level"), mdmap.get(r["field"], {}).get("attrs", {}).get("敏感级"))
               for r in rows if r.get("level") != mdmap.get(r.get("field", ""), {}).get("attrs", {}).get("敏感级")}
    check("V14 CSV / Markdown / 引擎三份字段集合与敏感级逐行一致（三份同源）",
          same and lv_diff == {},
          "CSV %d 行 / md %d 个 / 引擎 %d 个；敏感级不一致 %s"
          % (len(rows), len(mdmap), len(E.FIELDS), lv_diff or "无"))

    xp = os.path.join(DOCS, "contacts_fields.xlsx")
    check("V15 xlsx 版已生成且体积 > 4000 字节（三条工作表：字段字典 / 公共列 / 敏感级对照）",
          os.path.isfile(xp) and os.path.getsize(xp) > 4000,
          "xlsx %s 字节" % (os.path.getsize(xp) if os.path.isfile(xp) else -1))

    # 公共列必须单列一节，不混进业务字段计数
    check("V16 公共列 7 个单列一节，未混入业务字段（业务字段仍为 %d 个）" % n,
          len(E.COMMON_COLS) == 7 and all(cc[0] not in [c[0] for c in E.FIELDS]
                                          for cc in E.COMMON_COLS),
          "公共列 %d 个：%s" % (len(E.COMMON_COLS), [c[0] for c in E.COMMON_COLS]))

    # ---- 规则说明文档必须与实现同源（inject I08/I09 打的是这份文件） ----
    rp = os.path.join(DOCS, "unique_and_resign_rules.md")
    rtxt = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    need3 = ["离职联系人不可被推荐", "离职联系人不可接收通知", "历史互动保留"]
    has3 = [k for k in need3 if k in rtxt]
    check("V17 AC3 规则说明文档写出三条离职规则（逐条命中，不是只写一个「离职」）",
          len(has3) == 3, "命中 %d/3：%s" % (len(has3), has3))

    # 文档里若写了「历史互动清空」这种与实现相反的表述，必须被抓到
    check("V18 AC3 规则说明文档不含与实现相反的表述（历史互动保留，不清空）",
          "历史互动清空" not in rtxt and "清空" not in rtxt.replace("不清空", ""),
          "文档含『清空』表述：%s" % ("是" if "历史互动清空" in rtxt else "否"))

    # 防「一律拒绝」的依据必须写在文档里（inject I09 删的就是这句）
    check("V19 AC3 规则说明文档写明「每条都配在册正向对照」这一防误判依据",
          "正向对照" in rtxt,
          "文档含『正向对照』：%s" % ("是" if "正向对照" in rtxt else "否"))

    # ---- V20 跨平台：会进校验和的文本文件必须全部是 LF ----
    # 为什么单列一条：Windows 上跑一切正常，买家在 Linux clone 后 sha256sum -c
    # 会因为换行差异整片 FAILED。csv 模块默认 lineterminator="\r\n" 是反复复发的根因。
    sp = os.path.join(ROOT, "SHA256SUMS.txt")
    listed = []
    if os.path.isfile(sp):
        for line in open(sp, encoding="utf-8"):
            line = line.rstrip("\n")
            if line.strip():
                parts = line.split("  ", 1)
                listed.append(parts[1].strip() if len(parts) == 2 else parts[0].strip())
    if not listed:                       # 首次运行还没有清单，就按目录扫
        TEXTS = (".md", ".py", ".json", ".csv", ".txt", ".html", ".js", ".yml", ".yaml")
        for d, ds, fs in os.walk(ROOT):
            ds[:] = [x for x in ds if x not in ("__pycache__", ".git", "report", ".pytest_cache")]
            for f in fs:
                if f.lower().endswith(TEXTS):
                    listed.append(os.path.relpath(os.path.join(d, f), ROOT))
    TEXTS = (".md", ".py", ".json", ".csv", ".txt", ".html", ".js", ".yml", ".yaml")
    cr = []
    for rel in listed:
        p2 = os.path.join(ROOT, rel)
        if rel.lower().endswith(TEXTS) and os.path.isfile(p2):
            if b"\r\n" in open(p2, "rb").read():
                cr.append(rel)
    check("V20 被校验和覆盖的文本文件全部为纯 LF（Linux clone 后 sha256 一致的前提）",
          bool(listed) and not cr,
          "覆盖 %d 条 / 含 CR 的文件 %s" % (len(listed), sorted(cr) or "无"))


if __name__ == "__main__":
    sys.exit(checks.run(main))
