# 联系人对象字段字典

字段共 22 个，八项属性齐全（字段名 / 中文名 / 类型 / 必填 / 取值 / 来源 / 敏感级 / 说明与示例）。

敏感级四级：**L1** 系统标识与公开信息；**L2** 内部可见；**L3** 可直接识别个人的联系方式（手机号、openid、unionid、邮箱），界面必须脱敏；**L4** 敏感商业信息（本单无）。

## 一、字段总表

| 字段名 | 中文名 | 类型 | 必填 | 取值 | 来源 | 敏感级 | 覆盖类 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `contact_id` | 联系人ID | UUID | 是 | 系统生成 | 系统 | L1 | K1 身份识别 |
| `name` | 姓名 | string(2-30) | 是 | 中文/英文 | 用户输入或企业微信同步 | L2 | K1 身份识别 |
| `company_id` | 所属企业 | UUID | 是 | 引用企业表 | 用户输入 | L1 | K2 组织归属 |
| `job_title` | 职务 | string(0-40) | 否 | 自由文本 | 用户输入 | L2 | K3 决策信息 |
| `department` | 部门 | string(0-40) | 否 | 自由文本 | 用户输入 | L2 | K3 决策信息 |
| `is_decision_maker` | 是否决策人 | boolean | 是 | true/false | 用户勾选 | L2 | K3 决策信息 |
| `mobile` | 手机号 | string(11) | 否 | 大陆手机号 | 用户输入 | L3 | K1 身份识别 |
| `wechat_openid` | 微信身份标识 openid | string(28-32) | 否 | 微信 openid | 小程序授权 | L3 | K1 身份识别 |
| `wechat_unionid` | 微信身份标识 unionid | string(28-32) | 否 | 微信 unionid | 小程序授权 | L3 | K1 身份识别 |
| `email` | 邮箱 | string(0-120) | 否 | 邮箱格式 | 用户输入 | L3 | K1 身份识别 |
| `is_membership_verified` | 会员身份是否已认证 | boolean | 是 | true/false | 认证流程写入 | L1 | K4 认证状态 |
| `verify_method` | 认证方式 | enum | 否 | 营业执照/对公打款/人工审核 | 认证流程写入 | L1 | K4 认证状态 |
| `verified_at` | 认证时间 | timestamptz | 否 | ISO 8601 | 认证流程写入 | L1 | K4 认证状态 |
| `preferred_contact` | 偏好的联系方式 | enum | 是 | 电话/微信/邮箱 | 用户选择 | L2 | K5 联络偏好 |
| `accept_event_notice` | 是否接受活动通知 | boolean | 是 | true/false | 用户选择 | L2 | K5 联络偏好 |
| `owner_staff_id` | 负责员工 | UUID | 否 | 引用员工表 | 分配或转派写入 | L1 | K2 组织归属 |
| `last_interaction_at` | 最近互动时间 | timestamptz | 否 | ISO 8601 | 互动写入时更新 | L1 | K6 互动历史 |
| `first_interaction_at` | 首次互动时间 | timestamptz | 否 | ISO 8601 | 首次互动写入 | L1 | K6 互动历史 |
| `interaction_count` | 历史互动次数 | integer | 是 | ≥0 | 每次互动累加 | L1 | K6 互动历史 |
| `is_resigned` | 离职标记 | boolean | 是 | true/false | 用户或同步写入 | L2 | K7 离职状态 |
| `resigned_at` | 离职日期 | date | 否 | YYYY-MM-DD | 标记离职时写入 | L2 | K7 离职状态 |
| `source_channel` | 来源渠道 | enum | 是 | 官网/小程序/展会/转介绍/其他 | 用户选择 | L1 | K8 来源渠道 |

## 二、逐字段属性


### contact_id（联系人ID）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `contact_id` |
| 中文名 | 联系人ID |
| 类型 | UUID |
| 必填 | 是 |
| 取值 | 系统生成 |
| 来源 | 系统 |
| 敏感级 | L1 |
| 说明与示例 | 主键，全局唯一。示例 8f14e45f-…-4b1c |
| 覆盖类 | K1 身份识别 |

### name（姓名）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `name` |
| 中文名 | 姓名 |
| 类型 | string(2-30) |
| 必填 | 是 |
| 取值 | 中文/英文 |
| 来源 | 用户输入或企业微信同步 |
| 敏感级 | L2 |
| 说明与示例 | 联系人姓名。示例 示例联系人A |
| 覆盖类 | K1 身份识别 |

### company_id（所属企业）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `company_id` |
| 中文名 | 所属企业 |
| 类型 | UUID |
| 必填 | 是 |
| 取值 | 引用企业表 |
| 来源 | 用户输入 |
| 敏感级 | L1 |
| 说明与示例 | 一个联系人只属于一家企业。示例 企业-示例企业A |
| 覆盖类 | K2 组织归属 |

### job_title（职务）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `job_title` |
| 中文名 | 职务 |
| 类型 | string(0-40) |
| 必填 | 否 |
| 取值 | 自由文本 |
| 来源 | 用户输入 |
| 敏感级 | L2 |
| 说明与示例 | 如 行政经理。示例 行政经理 |
| 覆盖类 | K3 决策信息 |

### department（部门）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `department` |
| 中文名 | 部门 |
| 类型 | string(0-40) |
| 必填 | 否 |
| 取值 | 自由文本 |
| 来源 | 用户输入 |
| 敏感级 | L2 |
| 说明与示例 | 如 行政部。示例 行政部 |
| 覆盖类 | K3 决策信息 |

### is_decision_maker（是否决策人）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `is_decision_maker` |
| 中文名 | 是否决策人 |
| 类型 | boolean |
| 必填 | 是 |
| 取值 | true/false |
| 来源 | 用户勾选 |
| 敏感级 | L2 |
| 说明与示例 | 影响跟进优先级。示例 false |
| 覆盖类 | K3 决策信息 |

### mobile（手机号）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `mobile` |
| 中文名 | 手机号 |
| 类型 | string(11) |
| 必填 | 否 |
| 取值 | 大陆手机号 |
| 来源 | 用户输入 |
| 敏感级 | L3 |
| 说明与示例 | 入库加密并存哈希；界面脱敏展示。示例 138****0001 |
| 覆盖类 | K1 身份识别 |
| 脱敏展示 | `138****0001`（原文不入展示层） |

### wechat_openid（微信身份标识 openid）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `wechat_openid` |
| 中文名 | 微信身份标识 openid |
| 类型 | string(28-32) |
| 必填 | 否 |
| 取值 | 微信 openid |
| 来源 | 小程序授权 |
| 敏感级 | L3 |
| 说明与示例 | 同一应用内唯一；界面脱敏展示。示例 oX7aB2****wYz9 |
| 覆盖类 | K1 身份识别 |
| 脱敏展示 | `oX7aB2****wYz9`（原文不入展示层） |

### wechat_unionid（微信身份标识 unionid）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `wechat_unionid` |
| 中文名 | 微信身份标识 unionid |
| 类型 | string(28-32) |
| 必填 | 否 |
| 取值 | 微信 unionid |
| 来源 | 小程序授权 |
| 敏感级 | L3 |
| 说明与示例 | 同一开放平台下唯一；界面脱敏展示。示例 uN3kD8****aBc7 |
| 覆盖类 | K1 身份识别 |
| 脱敏展示 | `uN3kD8****aBc7`（原文不入展示层） |

### email（邮箱）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `email` |
| 中文名 | 邮箱 |
| 类型 | string(0-120) |
| 必填 | 否 |
| 取值 | 邮箱格式 |
| 来源 | 用户输入 |
| 敏感级 | L3 |
| 说明与示例 | 用于发通知；界面部分掩码。示例 li***@example.invalid |
| 覆盖类 | K1 身份识别 |
| 脱敏展示 | `li***@example.invalid`（原文不入展示层） |

### is_membership_verified（会员身份是否已认证）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `is_membership_verified` |
| 中文名 | 会员身份是否已认证 |
| 类型 | boolean |
| 必填 | 是 |
| 取值 | true/false |
| 来源 | 认证流程写入 |
| 敏感级 | L1 |
| 说明与示例 | 默认 false。示例 true |
| 覆盖类 | K4 认证状态 |

### verify_method（认证方式）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `verify_method` |
| 中文名 | 认证方式 |
| 类型 | enum |
| 必填 | 否 |
| 取值 | 营业执照/对公打款/人工审核 |
| 来源 | 认证流程写入 |
| 敏感级 | L1 |
| 说明与示例 | 认证通过后写入。示例 营业执照 |
| 覆盖类 | K4 认证状态 |

### verified_at（认证时间）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `verified_at` |
| 中文名 | 认证时间 |
| 类型 | timestamptz |
| 必填 | 否 |
| 取值 | ISO 8601 |
| 来源 | 认证流程写入 |
| 敏感级 | L1 |
| 说明与示例 | 认证通过时刻。示例 2026-03-02T10:00:00+08:00 |
| 覆盖类 | K4 认证状态 |

### preferred_contact（偏好的联系方式）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `preferred_contact` |
| 中文名 | 偏好的联系方式 |
| 类型 | enum |
| 必填 | 是 |
| 取值 | 电话/微信/邮箱 |
| 来源 | 用户选择 |
| 敏感级 | L2 |
| 说明与示例 | 默认 电话。示例 微信 |
| 覆盖类 | K5 联络偏好 |

### accept_event_notice（是否接受活动通知）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `accept_event_notice` |
| 中文名 | 是否接受活动通知 |
| 类型 | boolean |
| 必填 | 是 |
| 取值 | true/false |
| 来源 | 用户选择 |
| 敏感级 | L2 |
| 说明与示例 | 默认 true。示例 true |
| 覆盖类 | K5 联络偏好 |

### owner_staff_id（负责员工）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `owner_staff_id` |
| 中文名 | 负责员工 |
| 类型 | UUID |
| 必填 | 否 |
| 取值 | 引用员工表 |
| 来源 | 分配或转派写入 |
| 敏感级 | L1 |
| 说明与示例 | 当前负责的招商顾问。示例 员工-示例顾问A |
| 覆盖类 | K2 组织归属 |

### last_interaction_at（最近互动时间）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `last_interaction_at` |
| 中文名 | 最近互动时间 |
| 类型 | timestamptz |
| 必填 | 否 |
| 取值 | ISO 8601 |
| 来源 | 互动写入时更新 |
| 敏感级 | L1 |
| 说明与示例 | 离职后保留。示例 2026-03-05T15:20:00+08:00 |
| 覆盖类 | K6 互动历史 |

### first_interaction_at（首次互动时间）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `first_interaction_at` |
| 中文名 | 首次互动时间 |
| 类型 | timestamptz |
| 必填 | 否 |
| 取值 | ISO 8601 |
| 来源 | 首次互动写入 |
| 敏感级 | L1 |
| 说明与示例 | 离职后保留。示例 2026-01-08T09:30:00+08:00 |
| 覆盖类 | K6 互动历史 |

### interaction_count（历史互动次数）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `interaction_count` |
| 中文名 | 历史互动次数 |
| 类型 | integer |
| 必填 | 是 |
| 取值 | ≥0 |
| 来源 | 每次互动累加 |
| 敏感级 | L1 |
| 说明与示例 | 离职后保留、不再增加。示例 17 |
| 覆盖类 | K6 互动历史 |

### is_resigned（离职标记）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `is_resigned` |
| 中文名 | 离职标记 |
| 类型 | boolean |
| 必填 | 是 |
| 取值 | true/false |
| 来源 | 用户或同步写入 |
| 敏感级 | L2 |
| 说明与示例 | true 时不可推荐、不可接收通知。示例 false |
| 覆盖类 | K7 离职状态 |

### resigned_at（离职日期）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `resigned_at` |
| 中文名 | 离职日期 |
| 类型 | date |
| 必填 | 否 |
| 取值 | YYYY-MM-DD |
| 来源 | 标记离职时写入 |
| 敏感级 | L2 |
| 说明与示例 | 与 is_resigned 同真假。示例 2026-02-20 |
| 覆盖类 | K7 离职状态 |

### source_channel（来源渠道）

| 属性 | 取值 |
| --- | --- |
| 字段名 | `source_channel` |
| 中文名 | 来源渠道 |
| 类型 | enum |
| 必填 | 是 |
| 取值 | 官网/小程序/展会/转介绍/其他 |
| 来源 | 用户选择 |
| 敏感级 | L1 |
| 说明与示例 | 示例 展会 |
| 覆盖类 | K8 来源渠道 |
## 覆盖对照表

| 编号 | 情形 | 示例 |
| --- | --- | --- |
| K1 | 身份识别 | contact_id、name、mobile、wechat_openid、wechat_unionid、email |
| K2 | 组织归属 | company_id、owner_staff_id |
| K3 | 决策信息 | job_title、department、is_decision_maker |
| K4 | 认证状态 | is_membership_verified、verify_method、verified_at |
| K5 | 联络偏好 | preferred_contact、accept_event_notice |
| K6 | 互动历史 | last_interaction_at、first_interaction_at、interaction_count |
| K7 | 离职状态 | is_resigned、resigned_at |
| K8 | 来源渠道 | source_channel |
