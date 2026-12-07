# -*- coding: utf-8 -*-
"""交付物注入清单（供 tools/inject.py 用）。

与 tools/mutate.py 的分工：
  mutate 改 pkg/engine.py（规则坏了会被抓吗），跑前会重跑 gen 让 docs 跟上；
  inject 改 **docs/ 下的交付物本身**（文件缺了/内容被改坏了会被抓吗）。
本单交付物就是 docs 里的 xlsx / md / csv，所以 SKIP_GEN = True ——
注入后不能再跑 gen，否则注入被自己的生成步骤覆盖，每一处都会 MISSED。

每条六元组：(编号, 归属AC, 说明, 相对路径, 原文, 替换为)
  原文必须在文件里逐字存在，否则报 INVALID（既不算抓到也不算没抓到）。
"""
SKIP_GEN = True

INJECT = [
    ("I01", "AC1", "Markdown 里某个字段的属性被抹空（属性完整性断言必须红）",
     "docs/contacts_fields.md",
     "| 类型 | string(2-30) |", "| 类型 |  |"),

    ("I02", "AC1", "Markdown 里字段名被改成不存在的名字（与 CSV/引擎对不上）",
     "docs/contacts_fields.md",
     "### mobile（手机号）", "### mobile_no（手机号）"),

    ("I03", "AC2", "Markdown 里手机号脱敏形态被改坏（正文与函数不再一致）",
     "docs/contacts_fields.md",
     "138****0001", "138***0001"),

    ("I04", "AC2", "Markdown 里 openid 脱敏形态被改坏",
     "docs/contacts_fields.md",
     "oX7aB2****wYz9", "oX7a****wYz9"),

    ("I05", "AC2", "Markdown 删掉「脱敏展示」这一行的标注（表单里看不出该脱敏）",
     "docs/contacts_fields.md",
     "| 脱敏展示 | `uN3kD8****aBc7`（原文不入展示层） |", "| 展示 | 原文 |"),

    ("I06", "AC1", "CSV 里某字段敏感级被篡改（L2 冒充 L1）",
     "docs/contacts_fields.csv",
     "job_title,职务,string(0-40),否,自由文本,用户输入,L2,",
     "job_title,职务,string(0-40),否,自由文本,用户输入,L1,"),

    ("I07", "AC1", "CSV 里手机号一行被删（行数与引擎定义不再相等）",
     "docs/contacts_fields.csv",
     "mobile,手机号,string(11),否,大陆手机号,用户输入,L3,",
     "mobile_no,手机号,string(11),否,大陆手机号,用户输入,L3,"),

    ("I08", "AC3", "离职规则说明里第 3 条被改成「历史互动清空」（与实现相反）",
     "docs/unique_and_resign_rules.md",
     "| 3 | 历史互动保留 |", "| 3 | 历史互动清空 |"),

    ("I09", "AC3", "离职规则说明里「在册正向对照」那句被删（防一律拒绝的依据没了）",
     "docs/unique_and_resign_rules.md",
     "所以每条都配在册联系人的正向对照（必须 True）。", "。"),

    ("I10", "AC1", "覆盖表里某一类的字段清单被清空（并集不再等于全部字段）",
     "docs/coverage.csv",
     "K2,组织归属,company_id owner_staff_id", "K2,组织归属,"),
]

# ---- 字节级注入（文本替换表达不了的那一类）----
# 为什么单独一张表：inject 主流程按 utf-8 文本读改写，Python 的 universal newlines
# 会把 \r\n 归一成 \n，所以「把某文件改成 CRLF」这种缺陷在文本层根本注入不进去。
# 而 CRLF 恰恰是本项目反复复发的一类真实缺陷（csv 模块默认 lineterminator），
# 买家在 Linux clone 后 sha256sum -c 会整片 FAILED —— 必须有一条注入专测 V20。
# 四元组：(编号, 归属, 说明, 相对路径)；注入动作固定为「全文 \n -> \r\n」。
BIN_INJECT = [
    ("I11", "AC1", "把一份交付 CSV 的换行改成 CRLF（跨平台校验和必须红）",
     "docs/coverage.csv"),
]
