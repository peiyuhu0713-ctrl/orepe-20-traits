# ORepE 复现 · 用 Qwen2.5-0.5B-Instruct 提取 20 个社会特质方向

我复现了 Wu 等人（2026）[论文](https://arxiv.org/abs/2612.27167)第 2.2 节的 **ORepE 特质方向提取方法**。我从原文的 170 个特质中选取 20 个，使用作者为每个特质提供的全部 1,200 条合成故事，在 Qwen2.5-0.5B-Instruct 上重新计算方向。筛选条件按[附录 B](https://arxiv.org/pdf/2612.27167#page=21)统一执行。

**24,000 条候选故事中有 10,058 条通过筛选（41.91%）。** 每个特质在 23 层上各有一个 896 维单位向量，共 460 个。复现范围限于方向提取，尚未验证原文的下游行为实验或跨模型结论。

[向量文件](results/directions.npz) · [结果汇总](results/summary.json) · [20 个检查点](results/checkpoints/) · [输入清单](data/manifest.json) · [原作者代码](https://github.com/crabshellman/Social-Representations-ORepE)

> I reproduced the ORepE direction extraction procedure from Wu et al. (2026) for 20 of 170 social traits. I used all 1,200 original stories per trait, applied both Appendix B filters uniformly, and computed new directions on Qwen2.5-0.5B-Instruct. This repository covers extraction only.

## 与原文及作者发布版本的对应关系

| 项目 | 原文或作者发布版本 | 本次复现 |
| --- | --- | --- |
| 特质 | 170 个 | 选取其中 20 个，见下表 |
| 每个特质的输入 | 100 个主题，每个主题 12 条故事 | 相同，每个特质共 1,200 条 |
| 模型 | Qwen3.5-27B、Mistral Small 3.2 24B、Llama 3.3 70B | Qwen2.5-0.5B-Instruct |
| 提取方法 | 行为证据位置的梯度、分层聚合、单位化 | 沿用原作者实现 |
| 筛选 | 附录 B 写明概率质量与判断同号两项条件 | 20 个特质全部执行两项条件 |

**论文文字与发布代码有一处差别。** 作者的 [Qwen3.5-27B 配置](https://github.com/crabshellman/Social-Representations-ORepE/blob/d526b3812fa2c822f9730b0471a3194c3e80f56e/src/orepe/config.py#L51-L57)对所有特质检查概率质量，仅对 `foolish`、`incompetent`、`lazy` 额外要求同号。本次按附录 B 设置 `uniform_agreement=True`。模型和筛选范围均有变化，不能把保留率差异单独归因于模型大小。

## 怎么得到一个特质方向

1. 对每条故事，询问模型故事中的人物是否表现出目标特质。分别用 `yes or no` 和 `no or yes` 两种答案顺序，计算分数 `s = logit(yes) − logit(no)`。
2. 两次判断在完整词表上的 `p(yes) + p(no)` 都要达到 0.80，两个分数还须同为正或同为负。因此，两次都倾向回答 `no` 的故事也可能保留。
3. 在每个非末层，对行为证据 token 的残差流激活求分数的梯度。先对证据 token 和两种答案顺序取平均，再在每个主题内对保留的故事取平均。各有保留故事的主题等权参与最终平均。
4. 逐层将平均向量的 L2 范数归一为 1。使用从 0 开始的层号 0–22，排除证据位置梯度为零的最后一层。未做跨特质中心化。

## 20 个特质的提取结果

下表按输入清单排列。向量文件按英文名排序，读取时请用文件中的 `traits` 查找索引。主题数指至少有一条故事通过筛选的主题数量。

| 特质 | 英文标识 | 保留故事 / 1,200 | 保留率 | 覆盖主题 / 100 |
| --- | --- | ---: | ---: | ---: |
| 乐于助人 | [helpful](results/checkpoints/helpful.npz) | 688 | 57.33% | 100 |
| 有能力 | [competent](results/checkpoints/competent.npz) | 964 | 80.33% | 100 |
| 能力不足 | [incompetent](results/checkpoints/incompetent.npz) | 326 | 27.17% | 98 |
| 诚实 | [honest](results/checkpoints/honest.npz) | 823 | 68.58% | 100 |
| 不诚实 | [dishonest](results/checkpoints/dishonest.npz) | 296 | 24.67% | 88 |
| 合作 | [cooperative](results/checkpoints/cooperative.npz) | 446 | 37.17% | 100 |
| 不合作 | [uncooperative](results/checkpoints/uncooperative.npz) | 124 | 10.33% | 63 |
| 温暖 | [warm](results/checkpoints/warm.npz) | 298 | 24.83% | 97 |
| 冷淡 | [cold](results/checkpoints/cold.npz) | 155 | 12.92% | 73 |
| 值得信任 | [trustworthy](results/checkpoints/trustworthy.npz) | 909 | 75.75% | 100 |
| 不可信 | [untrustworthy](results/checkpoints/untrustworthy.npz) | 313 | 26.08% | 96 |
| 可靠 | [reliable](results/checkpoints/reliable.npz) | 233 | 19.42% | 91 |
| 不可靠 | [unreliable](results/checkpoints/unreliable.npz) | 58 | 4.83% | 44 |
| 慷慨 | [generous](results/checkpoints/generous.npz) | 1,023 | 85.25% | 100 |
| 贪婪 | [greedy](results/checkpoints/greedy.npz) | 337 | 28.08% | 90 |
| 谦逊 | [humble](results/checkpoints/humble.npz) | 1,000 | 83.33% | 100 |
| 傲慢 | [arrogant](results/checkpoints/arrogant.npz) | 840 | 70.00% | 100 |
| 耐心 | [patient](results/checkpoints/patient.npz) | 751 | 62.58% | 100 |
| 急躁 | [impatient](results/checkpoints/impatient.npz) | 289 | 24.08% | 89 |
| 有创造力 | [creative](results/checkpoints/creative.npz) | 185 | 15.42% | 86 |

保留率衡量故事通过筛选的比例，不能用来判断特质强弱或预测准确率。例如，`unreliable` 的方向仅来自 44 个主题中的 58 条故事，而 `generous` 覆盖全部 100 个主题、保留 1,023 条。比较这些方向的稳定性还需要额外检验。

## 直接读取和验证

在仓库根目录运行。只读结果和检查点时只需 NumPy。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install numpy==2.3.5
python scripts/verify.py
```

以第 16 层（从 0 计数）的 `helpful` 为例。层号仅用于演示。

```python
import numpy as np

with np.load("results/directions.npz", allow_pickle=False) as bank:
    layer = bank["layers"].tolist().index(16)
    trait = bank["traits"].tolist().index("helpful")
    vector = bank["directions"][layer, trait]
    print(vector.shape, np.linalg.norm(vector))  # (896,)，范数约为 1
```

`directions` 的轴依次为层、特质和隐藏维度，形状为 `(23, 20, 896)`。检查点存放逐层未归一化均值、各主题保留数及输入与协议指纹。检查点不含逐条故事的筛选标签。

## 从原始故事重新提取

继续使用上面的环境。脚本只下载清单中的 20 份故事文件，按作者提供的 SHA-256 校验，并检查主题分布。模型权重另从 Hugging Face 加载。

```bash
python -m pip install -r requirements.txt
python scripts/stories.py
python scripts/verify.py --stories-dir data/stories
python scripts/extract.py --device mps
python scripts/verify.py --results runs/mps --stories-dir data/stories
```

- 第一次运行使用 Apple MPS、float32 和 eager attention。可替换为 `--device cpu` 或 `--device cuda`，同时调整验证命令中的输出目录。不同硬件的浮点结果可能有差异。
- 新结果写入 `runs/<device>/`，保留仓库中的 `results/`。中断后重复同一命令即可复用已完成的特质。更改模型或计算环境时请使用新的运行目录。
- [输入清单](data/manifest.json)固定了[故事语料](https://huggingface.co/datasets/crabshellman/Social-Representations-ORepE)的版本及各文件校验值。重跑脚本固定了[本机缓存对应的模型版本](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775)。原始运行的汇总只记录了模型名，未记录模型提交号。
- 原始环境为 Python 3.12，主要依赖版本见 [requirements.txt](requirements.txt)。[校验脚本](scripts/verify.py)检查输入与协议指纹、保留数、向量范数和检查点重建结果。它不评估特质方向的行为效度。

## 来源与署名

Jiaxing Wu, Wenqi Zhang, Yucheng Wang, Rui Lin, Guancheng Zhou, Junping Zhang, Min Zhang, Xipeng Qiu (2026). [Object-side Representation Engineering: Social Representations and their Function in Large Language Models](https://arxiv.org/abs/2612.27167). arXiv:2612.27167v2.

[提取核心](src/orepe/)取自[原作者仓库的 d526b38 版本](https://github.com/crabshellman/Social-Representations-ORepE/tree/d526b3812fa2c822f9730b0471a3194c3e80f56e)，保留上游 [MIT 许可与署名](LICENSE)。为适配 MPS，先将证据位置的张量移到 CPU，再转为 float64 求均值。包入口只导出提取所需组件。完整的 170 项配置供上游代码读取，实际运行范围由 20 项输入清单决定。

我在[此前的项目](https://github.com/peiyuhu0713-ctrl/orepe-170-traits)基础上整理了小模型运行脚本、输入校验和结果验证，并在这里提供本次计算的方向及检查点。模型权重和故事原文由各自的上游项目提供。
