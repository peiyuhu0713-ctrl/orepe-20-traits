# 版权、许可与引用 / Attribution and licenses

[返回复现说明](README.md) · [原作者项目](https://github.com/crabshellman/Social-Representations-ORepE) · [原论文](https://arxiv.org/abs/2612.27167)

本仓库是 peiyuhu0713-ctrl 对 ORepE 方向提取步骤的独立复现。研究的是模型对材料中他人的社会印象。ORepE 方法的提出、原始研究设计和原始材料制作归功于论文作者。这里的模型设置和结果应与论文作者发布的实验分开报告。

## 1. 原论文 / Original research

Jiaxing Wu, Wenqi Zhang, Yucheng Wang, Rui Lin, Guancheng Zhou, Junping Zhang, Min Zhang, and Xipeng Qiu (2026). [Object-side Representation Engineering: Social Representations and their Function in Large Language Models](https://arxiv.org/abs/2612.27167). arXiv:2612.27167.

方法对应论文第 2.2 节与附录 B。本文档用自己的表述说明复现过程，Alex 例子只用于解释研究对象。仓库未附论文全文或原论文图表。

## 2. 代码与配置 / Software and configuration

**Copyright (c) 2026 OpenMOSS Team and Social Representations / ORepE Authors**

本仓库保留了[上游 MIT 许可全文](LICENSE)，包括版权、许可条件及免责条款。再分发上游软件的副本或实质部分时请保留版权和许可声明。原始文件见[指定版本的代码](https://github.com/crabshellman/Social-Representations-ORepE/tree/d526b3812fa2c822f9730b0471a3194c3e80f56e/src/orepe)和[许可](https://github.com/crabshellman/Social-Representations-ORepE/blob/d526b3812fa2c822f9730b0471a3194c3e80f56e/LICENSE)。

| 文件 | 来源和改动 |
|---|---|
| `src/orepe/bank.py`、`config.py`、`model.py`、`configs/*.json` | 与上游指定版本一致。配置保留完整特质列表以兼容提取程序。 |
| [extract.py](src/orepe/extract.py) | 为兼容 Apple MPS，将证据位置的激活和梯度移到 CPU 后再转为 float64 求均值。 |
| [包入口](src/orepe/__init__.py) | 精简为提取所需的导出项。 |
| [运行与验证脚本](scripts/) | 为这次复现整理，用于获取、检查输入，运行提取并验证保存结果。 |

## 3. 材料、模型与输出 / Inputs, model and outputs

- **合成材料**　原作者在 [Hugging Face 数据集卡](https://huggingface.co/datasets/crabshellman/Social-Representations-ORepE/blob/e99e7a05ea3451fcd09cef54c2155451a024b819/README.md)将此版本的许可标为 MIT。仓库提供[数据版本、特质清单和文件摘要](data/manifest.json)。运行脚本时，从原始发布地址另行下载所选 20 份材料。
- **模型**　[Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) 由 Qwen 团队发布。重跑脚本固定的版本使用 [Apache License 2.0](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/blob/7ae557604adf67be50417f59c2c2f167def9a775/LICENSE)。本仓库不分发模型权重。首次运行只记录了模型名，固定版本用于后续复现。
- **复现输出**　[方向、逐特质统计检查点及运行汇总](results/)来自本次小模型计算。检查点存储提取过程的统计量，不含语言模型权重。原作者的预计算方向、人物评分和下游评测数据库均未打包。关于上游第三方评测材料，参见[原作者的第三方声明](https://github.com/crabshellman/Social-Representations-ORepE/blob/d526b3812fa2c822f9730b0471a3194c3e80f56e/THIRD_PARTY_NOTICES.md)。

## 4. 如何引用 / How to cite

使用 ORepE 方法时请引用上面的原论文。使用本仓库的适配代码或实验数值时，请同时注明 [peiyuhu0713-ctrl/orepe-20-traits](https://github.com/peiyuhu0713-ctrl/orepe-20-traits)、所用提交号、模型和 20 特质范围。

This independent replication studies the model’s impressions of other people. Credit Wu et al. for the method, study design, source materials and original implementation. The changes here cover the extraction-only package interface, MPS-compatible averaging, the 20-trait run and its verification. The included directions and statistics were recomputed on Qwen2.5-0.5B-Instruct.

The upstream [MIT notice](LICENSE) is preserved in full. Keep that notice with copies or substantial portions of the software. The linked dataset card lists MIT. The separately downloaded Qwen checkpoint is subject to Apache 2.0. This repository does not distribute model weights, the full story texts or the paper’s evaluation datasets. Please cite the original paper for the method and identify this repository and commit when using the replication results.
