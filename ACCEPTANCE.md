# ACCEPTANCE — 逐条 AC 判定（原文 / 判定方式 / 复核命令 / 实际输出原文）

以下输出为 `python tools/verify.py` 在交付包内的真实 stdout，未经修改。

## AC1

**原文**：字段不少于 18 个，属性完整

**判定方式**：字段不少于 18 个，属性完整 —— 22 个业务字段，8 项属性逐格非空（空 0 处），覆盖 8 类且并集等于全部字段

**复核命令**：`python tools/verify.py（看 V01 / V02 / V03）`

**实际输出原文**：

```
[PASS] V01 AC1 字段数不少于 18 个（实测 22 个） 字段数 22 / 下限 18
[PASS] V02 AC1 交付的 Markdown 里八项属性逐格非空（逐字段解析，空缺逐个报出） 解析 22 个字段 × 8 属性 = 176 格，缺字段 []，空缺 0 处 []
[PASS] V03 AC1 交付的覆盖表（coverage.csv）8 类并集等于全部字段 解析到 8 类 / 并集 22 个 == 全部 22 个；逐类 {'K1': 6, 'K2': 2, 'K3': 3, 'K4': 3, 'K5': 2, 'K6': 3, 'K7': 2, 'K8': 1}
```

## AC2

**原文**：手机号与微信身份标识标为 L3，并写明脱敏展示格式

**判定方式**：手机号与微信身份标识标为 L3，并写明脱敏展示格式 —— mobile / wechat_openid / wechat_unionid / email 四字段敏感级恰为 L3；脱敏函数实测 138****0001、oX7aB2****wYz9、uN3kD8****aBc7，与字典「说明与示例」列逐字相同；非 L3 字段原样返回（反证）

**复核命令**：`python tools/verify.py（看 V05 / V06 / V07）`

**实际输出原文**：

```
[PASS] V05 AC2 交付的 Markdown 里手机号与微信身份标识（openid / unionid）敏感级恰为 L3 三字段实测 {'mobile': 'L3', 'wechat_openid': 'L3', 'wechat_unionid': 'L3'}；全表 L3 共 ['email', 'mobile', 'wechat_openid', 'wechat_unionid']
[PASS] V06 AC2 交付文件写的脱敏形态 == 字面量期望 == 函数实测输出（三方逐字相同） 逐字段 md={'mobile': '`138****0001`（原文不入展示层）', 'wechat_openid': '`oX7aB2****wYz9`（原文不入展示层）', 'wechat_unionid': '`uN3kD8****aBc7`（原文不入展示层）', 'email': '`li***@example.invalid`（原文不入展示层）'} / func={'mobile': '138****0001', 'wechat_openid': 'oX7aB2****wYz9', 'wechat_unionid': 'uN3kD8****aBc7', 'email': 'li***@example.invalid'} / 不一致 无
[PASS] V07 AC2 反证：非 L3 字段一律原样返回（不做过度的全表掩码） 非 L3 实测 {'name': '示例联系人A', 'job_title': '行政经理', 'company_id': '示例企业A', 'source_channel': '展会'}
[PASS] V06b AC2 同一字段的「说明与示例」与「脱敏展示」两处写法都与实测一致（文档内不许两个值） 两处不一致 无
```

## AC3

**原文**：离职规则说明：离职联系人不可被推荐、不可接收通知，历史互动保留

**判定方式**：离职规则说明：离职联系人不可被推荐、不可接收通知，历史互动保留 —— 三条各自断言（can_recommend=False / can_notify=False / interaction_count 与离职前相等），并各配在册联系人正向对照，防「一律拒绝」同时满足前两条

**复核命令**：`python tools/verify.py（看 V09 / V10 / V11 / V12）`

**实际输出原文**：

```
[PASS] V09 AC3 离职联系人不可被推荐（在册联系人必须可推荐，防一律拒绝） 离职 can_recommend=False / 在册 can_recommend=True
[PASS] V10 AC3 离职联系人不可接收通知（在册且接受通知者必须可通知） 离职 can_notify=False / 在册 can_notify=True
[PASS] V11 AC3 历史互动保留：条数与离职前相等、最近互动时间不清空 离职后 interaction_count=17（离职前 17）/ last_interaction_at=2026-03-05T15:20:00+08:00
[PASS] V12 AC3 反证：在册但不接受通知者 can_notify=False（与离职是两条独立条件） 在册+不接受通知 can_notify=False
[PASS] V11b AC3 补强：条数与离职前不等时 history_kept 必须返 False（数据要能区分两条分支） before=18 -> False / before=17 -> True
```

## 汇总

```
SUMMARY 26/26 PASS
```
