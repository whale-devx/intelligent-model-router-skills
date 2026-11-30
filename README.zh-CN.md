# Intelligent Model Router Skills

[English](README.md) · [ไทย](docs/README.th.md) · **简体中文**

在移交任务或创建子智能体之前，根据任务需求，从你**实际有权使用**的模型中选择。路由器给出选择理由、证据日期和排除原因；宿主决定是否执行。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-zh-CN-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-zh-CN-light.svg">
  <img src="docs/assets/banner-zh-CN-light.svg" alt="可用模型经过证据与策略筛选，得出推荐或经宿主授权的交接方案。" width="1200">
</picture>

## 安装并提出第一个请求

在项目中运行，然后选择智能体：

```sh
npx skills add whale-devx/intelligent-model-router-skills --skill intelligent-model-router
```

若要为当前用户安装，可运行：

```sh
npx skills add whale-devx/intelligent-model-router-skills --skill intelligent-model-router -g
```

若只为 Claude Code 安装到当前项目，可运行：

```sh
npx skills add whale-devx/intelligent-model-router-skills --skill intelligent-model-router -a claude-code
```

手动安装时，复制整个 `skills/intelligent-model-router/` 目录并保留脚本、资源和许可文件。只使用技能说明无需 Python。[安装指南](docs/GETTING-STARTED.md) · [各宿主与 API 客户端](docs/PORTABILITY.md)

> 在创建子智能体前使用 intelligent-model-router。读取宿主允许我访问的模型，为每个实际任务比较相关证据。保留现有权限、隐私规则和预算。证据不足时说明缺少什么；无法委派时只给建议。

## 从清单到选择

1. 宿主或用户提供获授权的模型清单，列明任务、能力、预算与隐私要求。
2. 排除不符合约束的模型，比较其余模型中足够新、来源独立且与任务相关的证据。
3. 返回选择、排除理由或证据缺口。若需交接，宿主必须重新核对权限并确认执行。

可以用它为下一项任务挑选模型，为职责不同的子智能体分别挑选模型，或在任务边界重新评估备选方案。若已验证的端点仍只得到推荐，请查看 `reasons` 中的宿主能力、授权和委派限制。[路由契约](skills/intelligent-model-router/references/contract.md) · [宿主协议](skills/intelligent-model-router/references/host-protocol.md)

| 返回状态 | 如何处理 |
| --- | --- |
| `needs_inventory` | 提供获授权的模型清单 |
| `no_eligible_models` | 检查哪些约束排除了所有候选模型 |
| `insufficient_evidence` | 查看 `evidence_coverage`，补充可比较的独立依据 |
| `selected` | 阅读选中模型及理由，再由宿主决定是否执行 |

## 运行离线示例

在仓库根目录使用 Python 3.10 或更新版本。示例中的模型与分数都是虚构的，固定日期用于复现该示例。实际请求应使用当前观测数据。

```sh
python skills/intelligent-model-router/scripts/route.py --input skills/intelligent-model-router/assets/example-request.json --as-of 2026-11-20
```

结果节选：

```json
{
  "status": "selected",
  "selected": {"id": "example-b"},
  "action": "recommend",
  "execution_status": "not_executed",
  "estimated_success_probability": null
}
```

这里的 `example-b` 是推荐结果。`execution_status` 表明模型没有执行任务；成功概率没有估计值。可运行离线测试：

```sh
python -m unittest discover -s tests -v
```

## 当前范围

`0.1.0-alpha.1` 支持手动提供模型清单、离线筛选、确定性排序、来源去重及有权限约束的操作提案。自动发现账号模型、导入实时排行榜、原生执行适配器和经校准的成功概率仍未实现。安装技能后，宿主原有的 Auto 模式继续按自身规则运行。技能和脚本不发送遥测；外部安装器有独立的隐私设置。[宿主验证清单](docs/HOST-TESTS.md) · [安装器隐私](docs/GETTING-STARTED.md#installer-privacy)

导入固定版本的 Arena 英文文本数据时，使用 `--request request.json` 核对端点映射。`unmapped:` 键不能提供质量分数。分享改编分数时应附上 `source_notice`，包含本地端点映射的完整报告应保留在本地。[Arena 导入](skills/intelligent-model-router/references/arena.md) · [结果解读](skills/intelligent-model-router/references/contract.md#diagnosing-insufficient-evidence)

## 文档与贡献

[文档目录](docs/README.md) · [证据来源](skills/intelligent-model-router/references/sources.md) · [路线图](docs/ROADMAP.md) · [贡献指南](CONTRIBUTING.md) · [安全策略](SECURITY.md)

项目代码和原创说明采用 Apache-2.0。第三方数据、基准和商标各自遵守原有条款。请勿在公开议题中提交凭据、私人提示词或个人模型清单。[许可证](LICENSE)
