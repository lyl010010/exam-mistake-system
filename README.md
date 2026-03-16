# 考研错题管理系统

一个基于 FastAPI 的个人考研错题管理系统，用来整理错题图片、打标签、记录复习过程，并逐步定位自己的薄弱知识点。

## 功能简介

- 上传并保存错题图片，支持一题多图
- 按科目、标签管理错题
- 查看错题详情与复习记录
- 标记掌握状态，辅助后续复习
- 使用 SQLite 本地存储数据，适合个人使用

## 技术栈

- 后端：FastAPI
- 模板：Jinja2
- 数据库：SQLite + SQLAlchemy
- 前端交互：HTMX
- 样式：Tailwind CSS

## 项目结构

```text
.
├─ app/
│  ├─ main.py
│  ├─ database.py
│  ├─ models.py
│  ├─ schemas.py
│  ├─ crud.py
│  ├─ templating.py
│  └─ routes/
├─ data/
├─ static/
├─ templates/
├─ uploads/
├─ project_spec.md
└─ requirements.txt
```

## 运行方式

1. 创建并激活虚拟环境

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. 安装依赖

```powershell
pip install -r requirements.txt
```

3. 启动项目

```powershell
uvicorn app.main:app --reload
```

4. 打开浏览器访问

```text
http://127.0.0.1:8000
```

## 数据说明

- SQLite 数据库默认保存在 `data/app.db`
- 上传的图片默认保存在 `uploads/`
- 应用启动时会自动初始化数据库表

## 当前页面

- `/`：错题列表
- `/upload`：上传错题
- `/health`：健康检查

## 开发说明

- 项目详细需求见 `project_spec.md`
- 当前系统面向个人使用，不包含复杂权限设计
- 如果后续扩展，可以增加统计图表、随机抽题、导出与间隔复习等能力
