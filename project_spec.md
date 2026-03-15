# 考研错题管理系统 V1

## 项目目标

这是一个个人使用的考研错题管理系统，用于：

1. 存储错题图片
2. 手动添加标签
3. 方便复习错题
4. 统计自己的薄弱知识点

系统只供个人使用，不需要复杂权限系统。

---

# 技术栈

后端：
- Python
- FastAPI
- SQLite

前端：
- HTML
- Tailwind CSS
- HTMX

图片存储：
- 本地文件夹

---

# 数据库设计

## subjects

存储科目

|字段|类型|
|---|---|
id|INTEGER PRIMARY KEY|
name|TEXT|
created_at|DATETIME|

示例：

数学  
数据结构  
操作系统

---

## mistakes

错题主体

|字段|类型|
|---|---|
id|INTEGER PRIMARY KEY|
subject_id|INTEGER|
note|TEXT|
source|TEXT|
created_at|DATETIME|
mastered|INTEGER|

mastered：
0 未掌握  
1 已掌握

---

## mistake_images

错题图片

|字段|类型|
|---|---|
id|INTEGER PRIMARY KEY|
mistake_id|INTEGER|
file_path|TEXT|
created_at|DATETIME|

一题可以有多张图片。

---

## tags

标签

|字段|类型|
|---|---|
id|INTEGER PRIMARY KEY|
name|TEXT|
created_at|DATETIME|

示例标签：

极限  
函数间断点  
经典题  
粗心

---

## mistake_tags

错题与标签关系

|字段|类型|
|---|---|
mistake_id|INTEGER|
tag_id|INTEGER|

一题可以有多个标签。

---

## reviews

复习记录

|字段|类型|
|---|---|
id|INTEGER PRIMARY KEY|
mistake_id|INTEGER|
review_time|DATETIME|
note|TEXT|
mastered|INTEGER|

每次复习可以写新的备注。

---

# 图片存储

所有图片保存在：

/uploads/

例如：

uploads/2026/04/001.jpg

数据库只存 file_path。

---

# 页面结构

## 1 错题列表（首页）

显示错题列表。

支持：

- 按科目筛选
- 按标签筛选
- 搜索备注
- 按时间排序

每个错题卡片显示：

- 缩略图
- 科目
- 标签
- 创建时间
- 复习次数
- 掌握状态

点击进入错题详情。

---

## 2 上传错题

录入新错题。

功能：

- 上传图片（支持多图）
- 选择科目
- 选择标签
- 新增标签
- 写备注
- 写来源
- 保存

保存后跳转回列表页。

---

## 3 错题详情页

显示：

- 大图
- 科目
- 标签
- 备注
- 来源
- 创建时间

显示复习记录列表：

- 复习时间
- 复习备注
- 是否掌握

按钮：

- 新增复习记录
- 编辑错题
- 删除错题

---

## 4 复习模式

支持三种复习方式：

1. 按时间复习
2. 按标签复习
3. 只看未掌握

复习时可以：

- 新增复习备注
- 标记是否掌握

---

## 5 标签管理

标签管理页面。

功能：

- 查看标签列表
- 新增标签
- 修改标签
- 删除标签

---

# API设计

需要实现以下API：

## 错题

GET /mistakes

获取错题列表

支持参数：

- subject
- tag
- search

---

POST /mistakes

创建错题

---

GET /mistakes/{id}

获取错题详情

---

DELETE /mistakes/{id}

删除错题

---

## 复习

POST /reviews

新增复习记录

---

## 标签

GET /tags

获取标签列表

POST /tags

新增标签

DELETE /tags/{id}

删除标签

---

# 项目目录结构

建议项目结构如下：

project/
│
├─ app/
│  ├─ main.py
│  ├─ database.py
│  ├─ models.py
│  ├─ schemas.py
│  ├─ crud.py
│  └─ routes/
│     ├─ mistakes.py
│     ├─ tags.py
│     ├─ subjects.py
│     └─ reviews.py
│
├─ templates/
│  ├─ layout.html
│  ├─ index.html
│  ├─ upload.html
│  ├─ detail.html
│  ├─ review.html
│  └─ tags.html
│
├─ static/
│  ├─ css/
│  └─ js/
│
├─ uploads/
│
├─ project_spec.md
└─ requirements.txt

说明：

- app/：FastAPI 后端代码
- routes/：API 路由模块
- templates/：HTML 页面
- static/：静态资源
- uploads/：存储错题图片

---

# 数据库初始化 SQL

```sql
CREATE TABLE subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE mistakes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER,
    note TEXT,
    source TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    mastered INTEGER DEFAULT 0
);

CREATE TABLE mistake_images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mistake_id INTEGER,
    file_path TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE mistake_tags (
    mistake_id INTEGER,
    tag_id INTEGER
);

CREATE TABLE reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mistake_id INTEGER,
    review_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    note TEXT,
    mastered INTEGER
);
```

---

# 未来可能扩展功能

V2可以考虑：

- 统计图表
- 错题导出
- 随机抽题
- 间隔复习算法

