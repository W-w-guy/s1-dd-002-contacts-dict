# -*- coding: utf-8 -*-
"""联系人对象字段字典 —— 引擎（字段定义 + 判定规则）。

本单的三条 AC 全部落在「定义是否完整、敏感级是否正确、规则是否可判定」上，
所以引擎里除了字段表，还提供三组可被断言调用的纯函数：
  mask(field, value)       脱敏展示（L3 才脱敏，其余原样返回）
  unique_ok(rows, cand)    同一企业内手机号唯一
  can_recommend / can_notify / history_kept  离职三规则
"""
from datetime import date

# ------------------------------------------------------------------ 字段定义
# (字段名, 中文名, 类型, 必填, 取值, 来源, 敏感级, 说明与示例)
FIELDS = [['contact_id', '联系人ID', 'UUID', '是', '系统生成', '系统', 'L1', '主键，全局唯一。示例 8f14e45f-…-4b1c'],
         ['name', '姓名', 'string(2-30)', '是', '中文/英文', '用户输入或企业微信同步', 'L2', '联系人姓名。示例 示例联系人A'],
         ['company_id', '所属企业', 'UUID', '是', '引用企业表', '用户输入', 'L1', '一个联系人只属于一家企业。示例 企业-示例企业A'],
         ['job_title', '职务', 'string(0-40)', '否', '自由文本', '用户输入', 'L2', '如 行政经理。示例 行政经理'],
         ['department', '部门', 'string(0-40)', '否', '自由文本', '用户输入', 'L2', '如 行政部。示例 行政部'],
         ['is_decision_maker', '是否决策人', 'boolean', '是', 'true/false', '用户勾选', 'L2', '影响跟进优先级。示例 false'],
         ['mobile', '手机号', 'string(11)', '否', '大陆手机号', '用户输入', 'L3', '入库加密并存哈希；界面脱敏展示。示例 138****0001'],
         ['wechat_openid', '微信身份标识 openid', 'string(28-32)', '否', '微信 openid', '小程序授权', 'L3', '同一应用内唯一；界面脱敏展示。示例 oX7aB2****wYz9'],
         ['wechat_unionid', '微信身份标识 unionid', 'string(28-32)', '否', '微信 unionid', '小程序授权', 'L3', '同一开放平台下唯一；界面脱敏展示。示例 uN3kD8****aBc7'],
         ['email', '邮箱', 'string(0-120)', '否', '邮箱格式', '用户输入', 'L3', '用于发通知；界面部分掩码。示例 li***@example.invalid'],
         ['is_membership_verified', '会员身份是否已认证', 'boolean', '是', 'true/false', '认证流程写入', 'L1', '默认 false。示例 true'],
         ['verify_method', '认证方式', 'enum', '否', '营业执照/对公打款/人工审核', '认证流程写入', 'L1', '认证通过后写入。示例 营业执照'],
         ['verified_at', '认证时间', 'timestamptz', '否', 'ISO 8601', '认证流程写入', 'L1', '认证通过时刻。示例 2026-03-02T10:00:00+08:00'],
         ['preferred_contact', '偏好的联系方式', 'enum', '是', '电话/微信/邮箱', '用户选择', 'L2', '默认 电话。示例 微信'],
         ['accept_event_notice', '是否接受活动通知', 'boolean', '是', 'true/false', '用户选择', 'L2', '默认 true。示例 true'],
         ['owner_staff_id', '负责员工', 'UUID', '否', '引用员工表', '分配或转派写入', 'L1', '当前负责的招商顾问。示例 员工-示例顾问A'],
         ['last_interaction_at', '最近互动时间', 'timestamptz', '否', 'ISO 8601', '互动写入时更新', 'L1', '离职后保留。示例 2026-03-05T15:20:00+08:00'],
         ['first_interaction_at', '首次互动时间', 'timestamptz', '否', 'ISO 8601', '首次互动写入', 'L1', '离职后保留。示例 2026-01-08T09:30:00+08:00'],
         ['interaction_count', '历史互动次数', 'integer', '是', '≥0', '每次互动累加', 'L1', '离职后保留、不再增加。示例 17'],
         ['is_resigned', '离职标记', 'boolean', '是', 'true/false', '用户或同步写入', 'L2', 'true 时不可推荐、不可接收通知。示例 false'],
         ['resigned_at', '离职日期', 'date', '否', 'YYYY-MM-DD', '标记离职时写入', 'L2', '与 is_resigned 同真假。示例 2026-02-20'],
         ['source_channel', '来源渠道', 'enum', '是', '官网/小程序/展会/转介绍/其他', '用户选择', 'L1', '示例 展会']]

ATTRS = ["字段名", "中文名", "类型", "必填", "取值", "来源", "敏感级", "说明与示例"]

# 公共列：单列一节，不混进业务字段凑数
COMMON_COLS = [
    ("id", "UUID", "主键"),
    ("org_id", "UUID", "租户（会员空间平台实例）"),
    ("site_id", "UUID", "会所站点，可空"),
    ("created_at", "timestamptz", "创建时刻"),
    ("created_by", "UUID", "创建人"),
    ("updated_at", "timestamptz", "最后更新时刻"),
    ("deleted_at", "timestamptz", "软删除时刻，非空表示已删除"),
]

L3_FIELDS = ["mobile", "wechat_openid", "wechat_unionid", "email"]
MIN_FIELDS = 18

CATS = [
    ("K1", "身份识别"),
    ("K2", "组织归属"),
    ("K3", "决策信息"),
    ("K4", "认证状态"),
    ("K5", "联络偏好"),
    ("K6", "互动历史"),
    ("K7", "离职状态"),
    ("K8", "来源渠道"),
]
CAT_MAP = {
    "contact_id": "K1", "name": "K1", "mobile": "K1", "wechat_openid": "K1",
    "wechat_unionid": "K1", "email": "K1",
    "company_id": "K2", "owner_staff_id": "K2",
    "job_title": "K3", "department": "K3", "is_decision_maker": "K3",
    "is_membership_verified": "K4", "verify_method": "K4", "verified_at": "K4",
    "preferred_contact": "K5", "accept_event_notice": "K5",
    "last_interaction_at": "K6", "first_interaction_at": "K6", "interaction_count": "K6",
    "is_resigned": "K7", "resigned_at": "K7",
    "source_channel": "K8",
}

CASES = FIELDS
COLS = ["field", "cn", "type", "required", "values", "source", "level", "note", "cat"]


def case_id(c):
    return c[0]


def cats_of(c):
    return [CAT_MAP[c[0]]] if c[0] in CAT_MAP else []


def row_of(c):
    return {
        "field": c[0], "cn": c[1], "type": c[2], "required": c[3],
        "values": c[4], "source": c[5], "level": c[6], "note": c[7],
        "cat": CAT_MAP.get(c[0], "?"),
        "attrs_complete": all(str(x).strip() for x in c),
    }


def evaluate(c):
    r = row_of(c)
    r["need_mask"] = c[6] == "L3"
    r["masked_example"] = mask(c[0], _example_of(c[7])) if c[6] == "L3" else None
    return r


# ------------------------------------------------------------------ 脱敏
def mask(field, value):
    """L3 字段脱敏；非 L3 原样返回（防「全表掩码」这种过度处理）。"""
    if field not in L3_FIELDS or value is None:
        return value
    s = str(value)
    if field == "mobile":
        return s[:3] + "****" + s[-4:] if len(s) >= 7 else "*" * len(s)
    if field in ("wechat_openid", "wechat_unionid"):
        return s[:6] + "****" + s[-4:] if len(s) >= 10 else "*" * len(s)
    if field == "email":
        local, _, dom = s.partition("@")
        if not dom:
            return "*" * len(s)
        keep = local[:2] if len(local) > 2 else local[:1]
        return keep + "***@" + dom
    return value


def _example_of(note):
    """说明与示例列里「示例 X」之后的部分。"""
    i = note.find("示例 ")
    return note[i + 3:].strip() if i >= 0 else ""


# ------------------------------------------------------------------ 唯一性
def unique_ok(rows, cand):
    """同一 org 内「企业 + 手机号」唯一。

    rows: 已有行，每行含 company_id / mobile / deleted_at
    cand: 待写入行
    返回 (ok, conflicts)
    """
    conflicts = []
    for r in rows:
        if r.get("deleted_at"):
            continue
        if r.get("company_id") != cand.get("company_id"):
            continue
        if r.get("mobile") and r.get("mobile") == cand.get("mobile"):
            conflicts.append(r)
    return (len(conflicts) == 0, conflicts)


# ------------------------------------------------------------------ 离职三规则
def can_recommend(contact):
    """离职联系人不可被推荐。"""
    return not bool(contact.get("is_resigned"))


def can_notify(contact):
    """离职联系人不可接收通知（活动通知与跟进提醒一并拦住）。"""
    if contact.get("is_resigned"):
        return False
    return bool(contact.get("accept_event_notice"))


def history_kept(contact, before_count=None):
    """历史互动保留：离职不改变条数，也不清空时间。

    传入 before_count 时断言条数不变；不传则只看非空。
    """
    n = contact.get("interaction_count")
    if before_count is not None:
        return n == before_count
    return n is not None and int(n) >= 0


def resign_problems(contact):
    """离职状态自洽性：is_resigned 与 resigned_at 必须同真假。"""
    r, d = bool(contact.get("is_resigned")), contact.get("resigned_at")
    if r and not d:
        return ["is_resigned=True 但缺少 resigned_at"]
    if not r and d:
        return ["resigned_at 非空但 is_resigned=False"]
    return []


def today():
    """可注入时钟；测试里 set_today_provider 冻结，默认取系统当天。"""
    return _TODAY[0]() if _TODAY[0] else date.today()


_TODAY = [None]


def set_today_provider(fn):
    _TODAY[0] = fn


def reset_today_provider():
    _TODAY[0] = None
