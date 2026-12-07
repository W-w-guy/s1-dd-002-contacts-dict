# -*- coding: utf-8 -*-
"""字段字典的 Markdown 渲染：开头给总表，之后每个字段一节，八个属性逐条列。"""


def md_head():
    """文档开头：说明 + 字段总表。

    gen.py 的流程是 md_head() 之后逐个 md_section(c)，中间不插别的内容，
    所以总表必须在这里**整张**输出（表头 + 22 行 + 分隔行），不能只开表头——
    只开不闭合会生成残表，结构上就缺了「属性完整」的样子。
    """
    from engine import CASES, CATS, CAT_MAP
    lab = dict(CATS)
    L = [
        "# 联系人对象字段字典",
        "",
        "字段共 %d 个，八项属性齐全（字段名 / 中文名 / 类型 / 必填 / 取值 / 来源 / 敏感级 / 说明与示例）。" % len(CASES),
        "",
        "敏感级四级：**L1** 系统标识与公开信息；**L2** 内部可见；"
        "**L3** 可直接识别个人的联系方式（手机号、openid、unionid、邮箱），界面必须脱敏；"
        "**L4** 敏感商业信息（本单无）。",
        "",
        "## 一、字段总表",
        "",
        "| 字段名 | 中文名 | 类型 | 必填 | 取值 | 来源 | 敏感级 | 覆盖类 |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for c in CASES:
        code = CAT_MAP.get(c[0], "")
        L.append("| `%s` | %s | %s | %s | %s | %s | %s | %s %s |"
                 % (c[0], c[1], c[2], c[3], c[4], c[5], c[6], code, lab.get(code, "")))
    L += ["", "## 二、逐字段属性", ""]
    return L


def md_section(c):
    """c = (字段名, 中文名, 类型, 必填, 取值, 来源, 敏感级, 说明与示例)"""
    from engine import CATS, CAT_MAP, mask
    label = dict(CATS).get(CAT_MAP.get(c[0], ""), "")
    ex = c[7]
    masked = mask(c[0], _raw_of(c))
    L = [
        "",
        "### %s（%s）" % (c[0], c[1]),
        "",
        "| 属性 | 取值 |",
        "| --- | --- |",
        "| 字段名 | `%s` |" % c[0],
        "| 中文名 | %s |" % c[1],
        "| 类型 | %s |" % c[2],
        "| 必填 | %s |" % c[3],
        "| 取值 | %s |" % c[4],
        "| 来源 | %s |" % c[5],
        "| 敏感级 | %s |" % c[6],
        "| 说明与示例 | %s |" % ex,
        "| 覆盖类 | %s %s |" % (CAT_MAP.get(c[0], ""), label),
    ]
    if c[6] == "L3":
        L.append("| 脱敏展示 | `%s`（原文不入展示层） |" % masked)
    return L


def _raw_of(c):
    """「说明与示例」列里「示例 X」之后的部分，作为脱敏函数的输入。"""
    i = c[7].find("示例 ")
    return c[7][i + 3:].strip() if i >= 0 else ""
