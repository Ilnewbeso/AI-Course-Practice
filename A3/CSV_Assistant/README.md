# CSV智能分析助手

## 项目简介

本项目是一个基于 LangChain、OpenAI/DeepSeek LLM 和 Streamlit 的智能 CSV 数据分析助手，支持本地和上传 CSV 文件的多模式分析。用户可通过现代 Web 界面，体验自然语言驱动的数据洞察、趋势分析、预测和联网搜索。

- **两大模式**：通用分析（销售/业务场景）与专注分析（结构/质量/洞察/相关性等）
- **多工具集成**：本地分析、预测、联网搜索
- **可视化**：趋势线、饼图、柱状图等
- **多轮对话与记忆**：支持上下文连续提问
- **支持中文与英文自然语言查询**

---

## 主要功能

| 功能                | 通用分析 | 专注分析 |
|---------------------|:--------:|:--------:|
| 销售趋势/热门产品   | ✅       | -        |
| 地区/客户分析       | ✅       | -        |
| 预测未来销售        | ✅       | -        |
| 结构/统计/质量分析  | ✅       | ✅       |
| 数据洞察/建议       | -        | ✅       |
| 相关性/模式分析     | -        | ✅       |
| 联网搜索            | ✅       | ✅       |
| 多轮对话/记忆       | ✅       | ✅       |
| 数据可视化          | ✅       | ✅       |

---

## 安装与环境配置

1. **克隆项目并进入目录**
   ```bash
   git clone <your-repo-url>
   cd CSV_Assistant
   ```

2. **创建虚拟环境并激活**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Mac/Linux
   source venv/bin/activate
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

4. **配置环境变量**
   - 复制模板并填写 `.env`（推荐）
     ```bash
     cp env_template.txt .env
     ```
   - 编辑 `.env`，填写你的 API 密钥（DeepSeek/OpenAI/博查搜索）

5. **（可选）运行部署检查**
   ```bash
   python test/check_deployment.py
   ```

---

## 启动应用

```bash
streamlit run main.py
```

- 访问本地地址（通常为 http://localhost:8501）
- 选择“通用分析”或“专注分析”模式
- 上传或使用默认电商销售数据
- 输入自然语言问题，获取分析结果与可视化

---

## 数据格式要求

推荐的 CSV 字段（以电商销售为例）：

- `order_id`：订单ID
- `user_id`：用户ID
- `product_name`：产品名称
- `category`：产品类别
- `unit_price`：单价
- `quantity`：数量
- `total_amount`：总金额
- `order_date`：订单日期
- `region`：地区
- `channel`：销售渠道
- `order_status`：订单状态
- `satisfaction_score`：满意度评分
- `is_new_customer`：是否新客户

---

## 主要文件结构

```
CSV_Assistant/
│
├── main.py                      # Streamlit主入口，集成两种分析模式
├── csv_assistant_general.py     # 通用分析Agent与工具（销售/预测/联网搜索）
├── csv_assistant_focused.py     # 专注分析Agent与工具（结构/质量/洞察/相关性）
├── search_tool.py               # 联网搜索工具（博查API）
├── config.py                    # 配置管理
├── ecommerce_sales.csv          # 示例电商销售数据
├── requirements.txt             # 依赖列表
├── env_template.txt             # 环境变量模板
└── README.md                    # 项目说明文档
```

---

## 常见问题与安全提示

- **API密钥安全**：请勿将 `.env` 文件上传到代码仓库，注意密钥泄露风险。
- **依赖兼容性**：推荐 Python 3.11，避免 3.13 及以上因部分依赖不兼容。
- **Windows环境**：如遇 `numpy` 或 `langchain` 安装问题，请先安装 Visual Studio Build Tools。
- **数据格式**：如自定义CSV字段，请确保与分析工具字段匹配，否则部分分析功能可能不可用。
- **联网搜索**：需配置博查API密钥，且网络需可访问外部API。

---

## 典型用法示例

- “请分析销售趋势”
- “哪些产品最受欢迎？”
- “各地区销售情况如何？”
- “预测下个月的销售情况”
- “请分析数据结构和缺失值”
- “数据中有哪些强相关性？”
- “请联网搜索2023年中国电商趋势 🌐”