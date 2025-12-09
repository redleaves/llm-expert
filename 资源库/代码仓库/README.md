# 💻 值得研究的开源项目

> **这些项目的代码值得深入学习**

---

## 🌟 入门级项目

| 项目 | GitHub | 说明 | 研究状态 |
|------|--------|------|:--------:|
| nanoGPT | karpathy/nanoGPT | ~300行实现GPT训练，入门首选 | ⬜ |
| minGPT | karpathy/minGPT | 更完整的GPT实现 | ⬜ |
| MiniMind | jingyaogong/minimind | 中文小模型，全流程训练 | ⬜ |

---

## 🔥 进阶级项目

### 训练框架
| 项目 | GitHub | 说明 | 研究状态 |
|------|--------|------|:--------:|
| OLMo | allenai/OLMo | 最透明的开源LLM训练 | ⬜ |
| Megatron-LM | NVIDIA/Megatron-LM | 工业级大规模训练 | ⬜ |
| GPT-NeoX | EleutherAI/gpt-neox | 20B+模型训练 | ⬜ |
| lit-gpt | Lightning-AI/lit-gpt | 简洁的GPT实现 | ⬜ |

### 微调工具
| 项目 | GitHub | 说明 | 研究状态 |
|------|--------|------|:--------:|
| LLaMA-Factory | hiyouga/LLaMA-Factory | 统一微调框架 | ⬜ |
| TRL | huggingface/trl | RLHF训练库 | ⬜ |
| Axolotl | OpenAccess-AI/axolotl | 微调工具 | ⬜ |

### 推理框架
| 项目 | GitHub | 说明 | 研究状态 |
|------|--------|------|:--------:|
| vLLM | vllm-project/vllm | PagedAttention，高吞吐 | ⬜ |
| llama.cpp | ggerganov/llama.cpp | CPU推理，量化 | ⬜ |
| TensorRT-LLM | NVIDIA/TensorRT-LLM | NVIDIA官方优化 | ⬜ |

---

## 📖 当前项目：DeepSeek-V3

我们当前就在 DeepSeek-V3 仓库中！

**重点研究文件**：
- `inference/model.py` - 模型架构（MLA + MoE）
- `inference/kernel.py` - FP8量化kernel
- `inference/generate.py` - 生成逻辑

---

## 📝 研究方法

1. **Clone 并运行**：先让代码跑起来
2. **阅读 README**：理解项目结构
3. **核心代码精读**：逐行理解关键代码
4. **写分析文档**：记录学习笔记
5. **尝试修改**：动手改代码加深理解

---

