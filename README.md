# 联系人对象字段字典初稿（22 字段 8 属性 + 唯一性与离职规则）

联系人对象字段字典。每个字段八项属性齐全；手机号与微信身份标识（openid / unionid）标 L3 并给出脱敏展示格式；另附同企业内手机号唯一约束与离职三规则（不可推荐、不可通知、历史互动保留）。

## 一条命令复跑

```
python tools/gen.py             # 重新生成 docs/ 下全部交付物
python tools/verify.py          # 逐条断言 AC（26 条），任何一条失败即非零退出
python -m pytest tests -q       # 用例逐条比对 CSV 期望值
python tools/mutate.py          # 变异测试：改坏引擎 9 处，每处都必须让 verify 变红
python tools/build_docs.py      # 由实跑结果重生成 README / DATA_PROVENANCE / ACCEPTANCE
python tools/make_zip.py        # 打包 + SHA256SUMS
```

## 目录

| 路径 | 内容 |
| --- | --- |
| `pkg/engine.py` | 业务规则引擎 + 示例定义 + 情形编号 |
| `pkg/render.py` | 逐例 Markdown 渲染 |
| `docs/contacts_fields.xlsx` | 联系人字段字典（「字段字典」页 22 行 8 属性 +「公共列」页 +「敏感级对照」页） |
| `docs/contacts_fields.md` | 同一份字典的 Markdown 版（与 xlsx 同源生成，内容逐格一致） |
| `docs/contacts_fields.csv` | CSV 版（22 行 10 列，便于脚本比对） |
| `docs/coverage.csv` | 8 类覆盖对照表（每类列出字段，并集 = 全部字段） |
| `docs/unique_and_resign_rules.md` | 唯一性约束说明 + 离职三规则说明（各带正反例） |
| `tools/verify.py` | AC 断言器（26 条，非零退出可接 CI） |
| `tools/mutate.py` | 变异测试（9 处） |
| `tools/pii_scan.py` | PII 扫描（手机 / 邮箱 / 身份证 / 银行卡） |
| `report/` | 本次双平台实跑日志（打包时快照，不参与校验和） |

## 口径说明

- 敏感级按四级标：L1 公开/系统标识；L2 内部可见（姓名、职务、部门、决策人、偏好）；L3 可直接识别个人的联系方式（手机号、openid、unionid、邮箱）；L4 敏感商业信息（本单无）。
- 手机号入库加密并存哈希（哈希用于撞单匹配），界面脱敏展示为 前 3 位 + **** + 后 4 位。
- wechat_openid 与 wechat_unionid 界面脱敏展示为 前 6 位 + **** + 后 4 位。
- 邮箱脱敏为 本地部分前 2 位 + *** + @ + 域名；本地部分不足 2 位时取 1 位。
- 非 L3 字段一律不脱敏，原样展示——过度掩码会让人无法核对。
- 同一 org 内「企业 + 手机号」唯一；换企业可重复，同企业不同手机号可共存；软删除行不参与唯一性判定。
- 离职联系人（is_resigned=true）不可被推荐、不可接收任何通知；历史互动（first/last_interaction_at、interaction_count）保留，离职后不再增加。
- is_resigned 与 resigned_at 必须同真假，两者不一致视为脏数据。
- 公共列 id/org_id/site_id/created_at/created_by/updated_at/deleted_at 单列一节，不混进业务字段计数。
