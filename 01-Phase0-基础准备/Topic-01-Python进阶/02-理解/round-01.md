# 📖 理解 Round 01：装饰器 (Decorator)

> **日期**：2025-12-07
> **状态**：✅ 已理解

---

## 🎯 本轮学习目标

掌握 Python 装饰器的原理和使用

---

## 📚 核心知识点

### 1. 函数是一等公民

Python 中函数可以像变量一样传递：

```python
def say_hello():
    print("Hello!")

# 函数可以赋值给变量
greet = say_hello

# 函数可以作为参数传给另一个函数
def call_twice(func):
    func()
    func()
```

> **类比**：和 Go 语言类似，函数是指向调用栈地址的指针

### 2. 装饰器的本质

> **一句话**：装饰器就是一个函数，接收一个函数，返回一个"增强版"的函数

```python
import time

def timer(func):
    """接收一个函数，返回一个带计时功能的新函数"""
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        print(f"耗时: {time.time() - start:.2f}秒")
        return result
    return wrapper
```

### 3. `@` 语法糖

```python
@timer
def my_task():
    print("任务完成")

# 完全等价于：
# my_task = timer(my_task)
```

> **类比**：比 Java 的切面（AOP）实现简单直接

### 4. 带参数的装饰器（装饰器工厂）

有括号 vs 无括号的区别：

| 形式 | 本质 | 等价于 |
|------|------|--------|
| `@timer` | 装饰器直接作用 | `func = timer(func)` |
| `@repeat(3)` | 装饰器工厂 | `func = repeat(3)(func)` |

```python
def repeat(n):
    """装饰器工厂：返回一个装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            for _ in range(n):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator  # 返回装饰器

@repeat(3)
def say_hello():
    print("Hello!")
# 执行流程：repeat(3) → 返回 decorator → decorator(say_hello) → 返回 wrapper
```

---

## ❓ 疑问与解答

### 疑问1：装饰器怎么导入导出？作用域是什么？

**答**：Python 的模块机制：

| 概念 | 说明 |
|------|------|
| 模块 | 每个 `.py` 文件就是一个模块 |
| 导出 | **默认全部导出**（无需 export 关键字） |
| 导入 | `from utils.decorators import timer` |
| 私有约定 | `_` 开头表示私有（约定，非强制） |

**使用示例**：
```python
# utils/decorators.py 定义
def timer(func):
    ...

# main.py 使用
from utils.decorators import timer

@timer
def my_func():
    ...
```

**与 Go 对比**：

| | Python | Go |
|---|--------|-----|
| 模块单位 | 文件 | 包(目录) |
| 导出方式 | 默认全部导出 | 首字母大写才导出 |
| 私有约定 | `_` 开头 | 首字母小写 |

### 疑问2：命名空间隔离机制？同名函数会冲突吗？

**答**：每个模块有独立命名空间，同名不冲突

```python
import module_a
import module_b
module_a.process()  # A的
module_b.process()  # B的，互不影响
```

**但 `from x import y` 会覆盖：**
```python
from a import foo  # foo 指向 A
from b import foo  # foo 被覆盖成 B
foo()  # 输出 B
```

**作用域查找规则 LEGB**：
| 层级 | 说明 |
|------|------|
| L - Local | 函数内部 |
| E - Enclosing | 外层函数（闭包） |
| G - Global | 模块级别 |
| B - Built-in | Python 内置 |

**Python 的"私有"是约定，非强制**：
| 写法 | 含义 |
|------|------|
| `name` | 公开 |
| `_name` | 约定私有（能访问，但不推荐） |
| `__name` | 名称改写（更难访问） |

---

## ✅ 检验问题

**问**：`@timer` 装饰后，`foo` 这个名字指向原函数还是 `wrapper`？

```python
@timer
def foo():
    print("foo")
```

**答**：指向 `wrapper`，是增强后的新函数，不是原函数。

---

## 📝 本轮小结

| 要点 | 掌握情况 |
|------|:--------:|
| 函数是一等公民 | ✅ |
| 装饰器 = 函数包装函数 | ✅ |
| `@` 是语法糖 | ✅ |
| 模块导入机制 | ✅ |
| 命名空间隔离（LEGB） | ✅ |
| `from import` 覆盖问题 | ✅ |
| 私有约定（`_` / `__`） | ✅ |

---

## 🔜 下一步

继续深入：
- [ ] 带参数的装饰器
- [ ] 多个装饰器叠加
- [ ] 保留原函数信息（`@functools.wraps`）
- [ ] 类装饰器

