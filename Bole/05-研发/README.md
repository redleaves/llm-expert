# 💻 研发

> 代码仓库、Spec 驱动开发、进度跟踪

---

## 📂 目录

```
05-研发/
├── README.md           # 本文件
├── bole/               # 代码仓库 ⭐
│   ├── frontend/       # 前端
│   ├── backend/        # 后端
│   ├── protocol/       # 协议定义
│   └── ...
├── spec/               # Spec 文档
│   └── ...
├── 进度跟踪.md          # 开发进度
└── 问题记录.md          # 开发中遇到的问题
```

---

## 📁 代码仓库

代码位于 `bole/` 目录。

### 特点

- Monorepo 架构（前端 + 后端 + 协议）
- 可配置为独立 Git 仓库（Submodule）
- AI 可同时访问设计文档和代码

### 配置为 Submodule（未来可选）

```bash
# 1. 在 GitHub 创建 bole 仓库
# 2. 初始化并推送
cd bole
git init
git add .
git commit -m "init: project structure"
git remote add origin git@github.com:xxx/bole.git
git push -u origin main

# 3. 在父仓库中添加为 submodule
cd ../..
git submodule add git@github.com:xxx/bole.git Bole/05-研发/bole
```

---

## 📋 Spec 驱动开发流程

```
需求 → Spec 文档 → Review → 开发 → 测试 → 上线
```

---

## 🎯 当前状态

✅ 工程结构已创建

---

## 📚 相关文档

- 产品定义：`../01-产品定义/`
- 交互设计：`../02-交互设计/`
- MVP 定义：`../03-MVP/`
- 技术设计：`../04-技术设计/`

