# -*- coding: utf-8 -*-
"""本单特有的交付物：xlsx 字段字典（三张工作表）与「唯一性 + 离职规则」说明。"""
import os

import engine as E

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font
    HAVE = True
except Exception:
    HAVE = False


def _sheet(wb, title, header, rows, widths):
    ws = wb.create_sheet(title)
    ws.append(header)
    for c in ws[1]:
        c.font = Font(bold=True)
    for r in rows:
        ws.append(list(r))
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + i)].width = w
    ws.freeze_panes = "A2"
    return ws


def write_extras(docs):
    out = []
    if HAVE:
        wb = Workbook()
        wb.remove(wb.active)
        _sheet(wb, "字段字典", list(E.ATTRS),
               [list(c) for c in E.FIELDS],
               [22, 22, 14, 8, 26, 20, 10, 46])
        _sheet(wb, "公共列", ["列名", "类型", "说明"],
               [list(c) for c in E.COMMON_COLS], [18, 16, 40])
        lv = {}
        for c in E.FIELDS:
            lv.setdefault(c[6], []).append(c[0])
        _sheet(wb, "敏感级对照", ["敏感级", "含义", "字段", "展示要求"],
               [[k, v, " ".join(lv.get(k, [])),
                 "界面必须脱敏" if k == "L3" else "原样展示"]
                for k, v in [("L1", "系统标识与公开信息"), ("L2", "内部可见"),
                             ("L3", "可直接识别个人的联系方式"),
                             ("L4", "敏感商业信息（本单无）")]],
               [10, 30, 60, 20])
        p = os.path.join(docs, "contacts_fields.xlsx")
        wb.save(p)
        out.append(p)

    p2 = os.path.join(docs, "unique_and_resign_rules.md")
    L = ["# 唯一性约束与离职规则说明", "",
         "## 一、同一企业内手机号唯一", "",
         "约束：同一 `org_id` 下，`company_id` + `mobile` 不得重复。",
         "",
         "| 场景 | 是否允许 | 依据 |", "| --- | --- | --- |",
         "| 同企业、同手机号 | 不允许 | 同一联系人被重复录入 |",
         "| 不同企业、同手机号 | 允许 | 同一人可能是两家企业的联系人 |",
         "| 同企业、不同手机号 | 允许 | 同企业多名联系人 |",
         "| 软删除行 + 新行同手机号 | 允许 | 已删除记录不参与唯一性判定 |",
         "", "判定函数：`engine.unique_ok(rows, cand)`，返回 (是否唯一, 冲突行)。", "",
         "## 二、离职规则（三条，互相独立）", "",
         "| # | 规则 | 判定函数 | 期望 |", "| --- | --- | --- | --- |",
         "| 1 | 离职联系人不可被推荐 | `can_recommend(c)` | 离职 False / 在册 True |",
         "| 2 | 离职联系人不可接收通知 | `can_notify(c)` | 离职 False / 在册且接受通知 True |",
         "| 3 | 历史互动保留 | `history_kept(c, 离职前条数)` | 条数不变、时间不清空 |",
         "",
         "三条互相独立的理由：若只测前两条，一个「把所有联系人都拒绝」的实现也能通过；"
         "所以每条都配在册联系人的正向对照（必须 True）。",
         "",
         "第 2 条还有一层：在册但 `accept_event_notice=false` 的联系人也必须 `can_notify=False`——"
         "「离职」与「不接受通知」是两个独立条件，不能只测其一。",
         "",
         "另：`is_resigned` 与 `resigned_at` 必须同真假，`resign_problems(c)` 在不一致时返回问题描述。",
         ""]
    with open(p2, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L))
    out.append(p2)
    return out
