<div align="center">
  <img src="docs/logo.svg" alt="小喵命理" height="76" />
  <h1>八字与紫微斗数 · 合婚与择偶 MCP 服务</h1>
  <p><strong>Bazi &amp; Ziwei Hehun / Partner Choice MCP Server</strong></p>
  <p>
    <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
    <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.10+-blue.svg" alt="Python 3.10+"></a>
    <a href="https://modelcontextprotocol.io/"><img src="https://img.shields.io/badge/MCP-Protocol%201.0+-green.svg" alt="MCP Standard"></a>
  </p>
</div>

专业、正统、严格物理隔离的 **八字合婚/择偶** 与 **紫微斗数合婚/择偶** 统一 MCP (Model Context Protocol) 微服务。

- **官方在线体验**：[小喵八字 (bz.zwds.org)](https://bz.zwds.org) | [紫微斗数 (pp.zwds.org)](https://pp.zwds.org)
- **品牌方案预览**：[品牌视觉设计规范](https://bz.zwds.org/logo-preview.html)

---

## 🌟 核心设计理念

### 1. 术数体系的绝对物理隔离
八字（四柱子平/盲派）与紫微斗数是两套认知模型完全独立的古典数术体系：
- **八字合婚与择偶**：以**日主**为本体、**配偶宫（日支）**为婚姻枢纽，重在夫妻宫**刑冲穿绝合破**做功、夫妻星（正财偏财/正官七杀）引动、以及双方五行生克与格局调候。
- **紫微斗数合婚与择偶**：以**命宫与福德宫**为精神性格契合点，以**夫妻宫**为婚恋动力源，重在**主星组合**、吉煞配置以及**生年四化/大限四化双盘互飞**。

本项目在架构设计上对两套体系实施彻底的物理隔离：
- **工具命名空间隔离**：`bazi_hehun_*` 专门处理八字四柱；`ziwei_hehun_*` 专门处理紫微斗数。
- **底层推演引擎隔离**：`service/bazi/engine.py` 绝不引入星曜与四化；`service/ziwei/engine.py` 绝不混入干支日主十神。
- **测试回归硬性约束**：内置反向封禁词断言，确保两套体系在数据结构、代码逻辑和 Prompt 层面绝不交叉混淆。

### 2. 实事求是：聚焦「核心需求与供给满足度」
传统的合婚推演容易陷入空洞的宿命定论或表面化的打分匹配，本服务将推演核心聚焦于实事求是的“需求诊断与实际供给”：
- **诊断命主核心需求**：由命盘出发，提炼命主在亲密关系中最在意的 1~2 个核心诉求点（严格不超过 2 个），直击本质。
- **检验对象实质供给**：穿透表面相处与初见热烈，客观审视对方命盘是否有能力长期承接命主的这 1~2 项核心诉求，评估其实质满足度。
- **在择偶对比中清晰呈现差异**：在 1 对 2 双向对比中，客观对比不同候选人能满足命主哪部分期待、各自存在何种相处成本。

### 3. 方法论传授，绝不预设结论或限制大模型
本 MCP 服务坚持“传授推演方法，不替模型指点江山”的原则：
- **提供纯粹的分析方法**：仅向大模型明确推演规范、身份边界与方法论逻辑，不塞入预设诱导性例子，不预先定义情感词汇。
- **核心需求作为非强制参考**：将“核心需求满足度”作为研判的重要参考条件，不强行设定机械死板的计算权重，绝不破坏大模型原有的全景命理自然推理。
- **实事求是，开放发挥**：不设定口枷式的言论约束，赋能大模型基于真实命盘结构直陈本质。

### 4. 命理推演与现实事实双轨核验
- **前置事实核验阻断**：在中立推演层内置 `relationship_fact_review`，对异地状态、婚史、生育态度、家庭阻力等重大现实事实未查明前保持克制，拦截直接下定论。
- **不脱离现实空谈**：将命理倾向与已知现实变量有机结合，实事求是地为用户提供具有现实参考价值的沟通与相处启示。

---

## 🛠️ MCP 工具矩阵

### 1. 通用关系推演阶段与事实核验（Agnostic）
| 工具名 | 说明 |
| :--- | :--- |
| `relationship_stage_update` | 向前端实时同步推演进度阶段（读取命盘 → 需求诊断 → 供给匹配 → 现实核验 → 最终解读） |
| `relationship_stage_get` | 查询当前推演进度（用于前端轮询与断线恢复） |
| `relationship_stage_clear` | 推演完成或异常时释放阶段状态缓存 |
| `relationship_fact_review` | **核心阻断器**：审核标出的重大现实事实（如异地、婚史、生育态度、家庭阻力），未明确前拦截直接下结论 |

### 2. 八字专区（四柱合婚 / 择偶对比）
| 工具名 | 说明 |
| :--- | :--- |
| `bazi_hehun_check_interaction` | 计算双人八字命盘的干支互动：夫妻宫六合、天干五合、**盲派六穿害**（子未/丑午/寅巳等）、相刑相冲等 |
| `bazi_hehun_needs_match` | 八字需求供给中立匹配器：提取命主五行喜忌/情感核心需求，核查对象命盘是否具有实质承接能力 |
| `bazi_hehun_build_prompt` | 构建双人八字合婚最终解读 Prompt（支持 `blind` 实战盲派 或 `academic` 子平学术派） |
| `bazi_partner_choice_build_prompt` | 构建八字择偶对比（命主 vs 候选人甲 vs 候选人乙）多盘解读 Prompt |

### 3. 紫微斗数专区（星盘合婚 / 择偶对比）
| 工具名 | 说明 |
| :--- | :--- |
| `ziwei_hehun_needs_match` | 紫微斗数星盘需求匹配器：基于命宫星曜与福德宫寄托，匹配候选对象宫星与四化飞化 |
| `ziwei_hehun_build_prompt` | 构建双人紫微斗数合婚最终解读 Prompt（主星性格、夫妻宫互照与双盘飞星） |
| `ziwei_partner_choice_build_prompt` | 构建紫微斗数择偶对比（1对2）解读 Prompt |

---

## 🚀 快速接入

### 环境准备
```bash
git clone https://github.com/juvechina/Bazi-ziwei-hehun.git
cd Bazi-ziwei-hehun

# 创建并激活 Python 3.10+ 虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 安装极简依赖 (fastmcp >= 0.4.0)
pip install -r requirements.txt
```

### 1. 本地 stdio 模式 (适用于 OpenCode / Claude Desktop / Cursor)
在 Claude Desktop 配置 `claude_desktop_config.json` 或 OpenCode 配置中增加：
```json
{
  "mcpServers": {
    "bazi-ziwei-hehun": {
      "command": "/path/to/Bazi-ziwei-hehun/.venv/bin/python",
      "args": ["/path/to/Bazi-ziwei-hehun/server.py", "--transport", "stdio"]
    }
  }
}
```

### 2. 独立微服务运行 (SSE / streamable-http 模式)
作为常驻微服务运行在私有集群或服务器端口：
```bash
python server.py --transport streamable-http --host 0.0.0.0 --port 18106
```

---

## 🧪 单元回归测试

仓库内置严谨的术数隔离测试用例（包括夫妻宫六穿、中立阻断与反术语交叉验证）：

```bash
python3 -c "
import sys; sys.path.insert(0, '.')
from tests.test_isolation import *
test_stage_pipeline()
test_fact_review_blocking()
test_bazi_interaction_blind_chuan()
test_bazi_prompt_isolation()
test_ziwei_prompt_isolation()
print('ALL TESTS PASSED!')
"
```

---

## 📂 代码结构

```
Bazi-ziwei-hehun/
├── server.py                   # 统一 MCP 服务端（注册 bazi、ziwei 与 relationship 工具）
├── service/
│   ├── common/
│   │   ├── __init__.py
│   │   └── pipeline.py         # 命理中立推演阶段与事实核验阻断逻辑
│   ├── bazi/
│   │   ├── __init__.py
│   │   └── engine.py           # 八字合婚/择偶专用引擎（盲派穿绝、子平生克、提示词）
│   └── ziwei/
│       ├── __init__.py
│       └── engine.py           # 紫微斗数合婚/择偶专用引擎（宫位星曜、四化互飞）
├── tests/
│   └── test_isolation.py       # 严格物理隔离验证与防术语混淆用例
├── docs/                       # 小喵命理品牌与矢量图标资产
│   ├── banner.svg
│   ├── logo-cat.svg
│   └── wordmark-xiaomiao.svg
├── requirements.txt            # Python 依赖清单
├── LICENSE                     # MIT 开源协议
└── README.md
```

---

## 📜 免责声明

1. 本 MCP 工具仅供命理学文化交流、逻辑推演与人际互动沟通研究。
2. 命理测算不能替代现实生活中的直接沟通、独立思考、法律咨询与专业心理咨询。
3. 任何依据本工具推演结果作出的现实婚姻或感情决策，由用户自主承担责任。

---

## 📄 开源许可证

本项目基于 [MIT License](LICENSE) 开源发布。
欢迎 Star ⭐️ 与 Pull Request 共同完善传统数术的标准化与现代化 AI 落地！
