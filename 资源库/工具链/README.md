# 🛠 工具链

> **LLM 开发常用工具汇总**

---

## 💻 开发环境

| 工具 | 用途 | 官网 |
|------|------|------|
| Python 3.10+ | 主要编程语言 | python.org |
| PyTorch | 深度学习框架 | pytorch.org |
| CUDA | GPU 计算 | nvidia.com |
| Conda/Mamba | 环境管理 | conda.io |

---

## 📦 核心库

### 深度学习
| 库 | 用途 |
|------|------|
| torch | 深度学习框架 |
| transformers | HuggingFace模型库 |
| datasets | 数据集处理 |
| tokenizers | 分词器 |
| accelerate | 分布式训练 |

### 训练
| 库 | 用途 |
|------|------|
| deepspeed | 大规模训练优化 |
| flash-attn | Flash Attention |
| bitsandbytes | 量化训练 |
| peft | 高效微调（LoRA等） |

### 推理
| 库 | 用途 |
|------|------|
| vllm | 高吞吐推理 |
| llama-cpp-python | CPU推理 |
| auto-gptq | GPTQ量化 |
| autoawq | AWQ量化 |

---

## 📊 实验管理

| 工具 | 用途 | 官网 |
|------|------|------|
| Weights & Biases | 实验追踪 | wandb.ai |
| MLflow | ML生命周期管理 | mlflow.org |
| TensorBoard | 训练可视化 | tensorflow.org |

---

## 🔧 开发工具

| 工具 | 用途 |
|------|------|
| VS Code | 代码编辑 |
| Jupyter | 交互式开发 |
| Git | 版本控制 |
| Docker | 容器化 |

---

## ☁️ 云平台

| 平台 | 说明 |
|------|------|
| Google Colab | 免费GPU |
| Kaggle | 免费GPU + 数据集 |
| Lambda Labs | GPU云 |
| RunPod | GPU云 |
| AutoDL | 国内GPU云 |

---

## 📝 常用命令速查

### PyTorch
```python
# 检查GPU
import torch
print(torch.cuda.is_available())
print(torch.cuda.device_count())
```

### 环境管理
```bash
# 创建环境
conda create -n llm python=3.10
conda activate llm

# 安装PyTorch
pip install torch --index-url https://download.pytorch.org/whl/cu118
```

---

