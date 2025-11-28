# 现代足球演变分析仪表盘 / Modern Football Evolution Analysis Dashboard

[![Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://streamlit.io)

这是一个基于Streamlit构建的交互式数据可视化仪表盘，旨在通过对过去30年五大联赛的球员数据进行深入分析，揭示现代足球在**战术风格**、**比赛节奏**和**球员角色**等方面的演变。

This is an interactive data visualization dashboard built with Streamlit, designed to reveal the evolution of modern football in aspects such as **tactical styles**, **game pace**, and **player roles** by deeply analyzing player data from the top five leagues over the past 30 years.

## 📊 项目概述 / Project Overview

本项目利用来自[Kaggle Dataset: Football Players Stats 1992-2025](https://www.kaggle.com/datasets/vivovinco/football-players-stats-19922025)的数据集，该数据集聚合了来自[FBref](https://fbref.com/)的公开数据，涵盖了1992年至2026年期间欧洲五大联赛（英超、西甲、意甲、德甲、法甲）的球员赛季表现。

The project utilizes data from the [Kaggle Dataset: Football Players Stats 1992-2025](https://www.kaggle.com/datasets/vivovinco/football-players-stats-19922025), which aggregates public data from [FBref](https://fbref.com/), covering player season performances in Europe's top five leagues (Premier League, La Liga, Serie A, Bundesliga, Ligue 1) from 1992 to 2026.

## 🚀 功能特性 / Features

### 🎛 全局筛选器 / Global Filters
- 按赛季范围筛选数据 / Filter data by season range
- 按联赛筛选数据 / Filter data by league
- 按球员位置筛选数据 / Filter data by player position
- 按最低上场时间筛选数据 / Filter data by minimum minutes played

### 📈 主要分析模块 / Main Analysis Modules

1. **🏆 绝代双骄：史诗对决 / The G.O.A.T. Debate: An Epic Rivalry**
   - 对比任意两位球员的个人荣誉 / Compare personal honors of any two players
   - 对比球员在不同赛季的表现数据 / Compare player performance data across different seasons
   - 支持多种指标对比（进球、助攻、xG、xA等）/ Support multiple metrics comparison (goals, assists, xG, xA, etc.)

2. **📈 时代脉搏：足球战术风格的深层演变 / Pulse of the Times: A Deep Dive into Football's Tactical Evolution**
   - 比赛强度演变分析（进攻vs防守行为）/ Match intensity evolution analysis (attacking vs defensive actions)
   - 进攻效率分析（预期进球vs实际进球）/ Attacking efficiency analysis (expected goals vs actual goals)
   - 自定义指标趋势分析 / Custom metric trend analysis

3. **⚽ 重新定义位置：从"后卫"到"翼卫" / Redefining Positions: From 'Defender' to 'Wing-back'**
   - 不同位置球员创造力的跨时代对比 / Cross-era comparison of creativity by player position
   - 特定位置球员进攻贡献的趋势分析 / Trend analysis of offensive contributions for specific positions

4. **🌍 深度挖掘：联赛风格与世界人才分布 / Deeper Dive: League Styles & Global Talent Distribution**
   - 联赛战术风格热力图对比 / League tactical style heatmap comparison
   - 联赛战术风格雷达画像 / League tactical style radar profiles
   - 世界足球人才地理分布图 / Global football talent distribution map

5. **📋 数据质量与处理说明 / Data Quality & Processing Report**
   - 数据清洗过程详解 / Detailed explanation of data cleaning process
   - 特征工程说明 / Feature engineering explanation
   - 数据源与局限性分析 / Data source and limitation analysis

## 📦 技术栈 / Tech Stack

- [Streamlit](https://streamlit.io/) - 用于构建Web应用框架 / For building the web application framework
- [Pandas](https://pandas.pydata.org/) - 用于数据处理和分析 / For data processing and analysis
- [NumPy](https://numpy.org/) - 用于数值计算 / For numerical computing
- [Plotly](https://plotly.com/python/) - 用于交互式数据可视化 / For interactive data visualization

## 📋 环境要求 / Requirements

- Python 3.8+
- 详见 `requirements.txt` 文件 / See `requirements.txt` file for details

## ▶️ 快速开始 / Quick Start

1. 克隆项目仓库 / Clone the repository:
   ```bash
   git clone <repository-url>
   cd StreamlitApp25_20252209_Yibo Wang_WUT
   ```
2. 创建并激活虚拟环境（推荐）/ Create and activate a virtual environment (recommended):
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```
3. 安装依赖项 / Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. 运行应用 / Run the application:
   ```bash
   streamlit run app.py
   ```
   应用将在浏览器中自动打开 / The application will automatically open in your browser

## 🗂 项目结构 / Project Structure

```plainText
.
├── All_Players_1992-2025.csv     # 历史球员数据文件 / Historical player data file
├── Season_2025-2026.csv          # 2025-2026赛季数据文件 / 2025-2026 season data file
├── app.py                        # 主应用文件 / Main application file
├── utils.py                      # 工具函数文件 / Utility functions file
├── requirements.txt              # 项目依赖文件 / Project dependencies file
├── Readme.md                     # 项目说明文件 / Project README file
├── image/                        # 图片资源文件夹 / Image resources folder
│   ├── WUT-Logo.png              # 武汉理工大学Logo / Wuhan University of Technology Logo
│   └── efrei.png                 # Efrei Paris Logo
└── pages/                        # 页面文件夹 / Pages folder
    ├── 1_🏆_Hook_Messi_vs_Ronaldo.py           # 绝代双骄对比页面 / GOAT debate page
    ├── 2_📈_Context_Game_Evolution.py           # 比赛演变分析页面 / Game evolution analysis page
    ├── 3_⚽_Insights_Player_Roles.py            # 球员角色洞察页面 / Player roles insights page
    ├── 4_🌍_Deaper_Dive_League_Styles.py       # 联赛风格深入分析页面 / League styles deep dive page
    └── 5_📋_Data_Quality_Report.py              # 数据质量报告页面 / Data quality report page
```

## 🧠 核心功能详解 / Core Functionality Details

### 全局筛选器 / Global Filters
应用提供强大的全局筛选功能，用户可以通过侧边栏筛选数据：
The application provides powerful global filtering capabilities, allowing users to filter data through the sidebar:

- **赛季范围选择 / Season Range Selection**: 选择分析的赛季区间 / Select the season range for analysis.
- **联赛选择 / League Selection**: 选择一个或多个联赛进行分析 / Select one or more leagues for analysis.
- **球员位置选择 / Player Position Selection**: 根据位置筛选球员数据 / Filter player data based on position.
- **最低上场时间 / Minimum Minutes Played**: 设定最小上场分钟数阈值 / Set a threshold for minimum minutes played.

所有分析页面都会实时响应筛选器的选择，确保分析的一致性和准确性。
All analysis pages respond to the filter selections in real-time, ensuring consistency and accuracy of the analysis.

### 数据处理 / Data Processing
项目采用以下数据处理流程：
The project adopts the following data processing workflow:

1. **数据加载 / Data Loading**: 从CSV文件加载历史和当前赛季数据 / Load historical and current season data from CSV files.
2. **数据清洗 / Data Cleaning**:
   - 删除关键信息缺失的记录 / Remove records with missing key information.
   - 填充数值型缺失值（0或中位数）/ Impute numerical missing values (with 0 or median).
   - 处理异常值和无穷值 / Handle outliers and infinite values.
3. **特征工程 / Feature Engineering**:
   - 创建时代分类（Era）/ Create an 'Era' classification.
   - 提取主要位置（Main Position）/ Extract the 'Main Position'.
   - 计算每90分钟指标 / Calculate per 90 minutes metrics.
   - 计算射正率等比率指标 / Calculate ratio metrics such as shooting accuracy.

### 可视化组件 / Visualization Components
项目使用Plotly创建丰富的交互式图表：
The project uses Plotly to create a rich set of interactive charts:

- **折线图 / Line Chart**: 展示趋势变化 / To show trend changes.
- **柱状图 / Bar Chart**: 对比不同类别的数据 / To compare data across different categories.
- **热力图 / Heatmap**: 显示多维数据关系 / To display multi-dimensional data relationships.
- **雷达图 / Radar Chart**: 展示多维度特征画像 / To present multi-dimensional feature profiles.
- **地图 / Map**: 展示地理分布数据 / To show geographical distribution data.

## 📈 数据说明 / Data Description

### 数据源 / Data Source
数据来源于Kaggle上的公开数据集，包含：
The data comes from a public dataset on Kaggle, including:

- **时间跨度 / Time Span**: 1992年至2026年 / 1992 to 2026.
- **覆盖联赛 / Leagues Covered**: 英超、西甲、意甲、德甲、法甲 / Premier League, La Liga, Serie A, Bundesliga, Ligue 1.
- **数据类型 / Data Type**: 球员赛季统计数据 / Player season statistics.

### 关键字段 / Key Fields
- **Player**: 球员姓名 / Player's Name
- **Season**: 赛季 / Season
- **Nation**: 国籍 / Nationality
- **Pos**: 场上位置 / Position on the field
- **Age**: 年龄 / Age
- **Gls**: 进球数 / Goals
- **Ast**: 助攻数 / Assists
- **xG**: 预期进球 / Expected Goals
- **xA**: 预期助攻 / Expected Assists
- **90s**: 上场时间（90分钟为单位）/ Minutes played (in 90-minute units)

## ⚠️ 注意事项 / Notes

- 高级统计数据（如xG, xA）在2017年之前的数据可能不完整。/ Advanced statistics (like xG, xA) may be incomplete for data before 2017.
- 部分图表仅显示筛选条件下的数据。/ Some charts only display data based on the selected filter criteria.
- 球员位置基于数据中的第一个位置标签。/ Player positions are based on the first position tag in the data.

## 👥 开发者信息 / Developer Information

- **开发者 / Developer**: Yibo Wang
- **课程 / Course**: Data Visualization 2025
- **指导教师 / Instructor**: Prof. Mano Mathew
- **院校 / Institutions**:
  - 武汉理工大学 / Wuhan University of Technology
  - Efrei Paris

## 📄 许可证 / License
本项目仅供学习和研究使用。

This project is for learning and research purposes only.