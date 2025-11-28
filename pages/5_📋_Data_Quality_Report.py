import streamlit as st
import pandas as pd
import plotly.express as px

# --- 页面配置 / Page Configuration ---
st.set_page_config(page_title="数据质量报告 / Data Quality Report", page_icon="📋", layout="wide")

st.title("📋 数据质量与处理说明 / Data Quality & Processing Report")
st.markdown("一个可靠的数据分析建立在高质量的数据之上。本页详细介绍了我们数据的来源、处理流程以及潜在的局限性。 / Reliable data analysis is built on high-quality data. This page details our data sources, processing workflow, and potential limitations.")
st.divider()

# --- 数据加载和安全检查 / Data Loading and Safety Check ---
if 'raw_df' not in st.session_state or 'df' not in st.session_state:
    st.warning("⚠️ 请返回主页或调整侧边栏筛选器以加载数据。 / ⚠️ Please return to the homepage or adjust the sidebar filters to load the data.")
    st.stop()

raw_df = st.session_state.raw_df
df = st.session_state.df

# --- 创建标签页 / Create Tabs ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 **概览 / Overview**",
    "🧹 **数据清洗 / Data Cleaning**",
    "🛠️ **特征工程 / Feature Engineering**",
    "📜 **来源与局限性 / Source & Limitations**"
])


# --- 第一个标签页：概览 / Tab 1: Overview ---
with tab1:
    st.subheader("数据规模快照 / Data Scale Snapshot")
    col1, col2, col3 = st.columns(3)
    col1.metric("原始数据行数 / Raw Data Rows", f"{raw_df.shape[0]:,}")
    col2.metric("清洗后数据行数 / Cleaned Data Rows", f"{df.shape[0]:,}")
    col3.metric("保留数据比例 / Data Retention Rate", f"{(df.shape[0] / raw_df.shape[0] * 100):.2f}%")
    
    st.divider()
    
    st.subheader("原始数据样本 / Raw Data Sample")
    st.caption("这是从文件中直接读取的、未经任何处理的数据。注意其中存在大量的 `NaN` (Not a Number) 值。 / This is the data read directly from the file, without any processing. Note the large number of NaN (Not a Number) values.")
    st.dataframe(raw_df.head(10))


# --- 第二个标签页：数据清洗 / Tab 2: Data Cleaning ---
with tab2:
    st.subheader("1. 识别并可视化缺失值 / 1. Identifying and Visualizing Missing Values")
    st.markdown("在数据清洗的第一步，我们识别了原始数据中的缺失值。下图展示了缺失条目最多的前15个字段。 / In the first step of data cleaning, we identified missing values in the raw data. The chart below shows the top 15 columns with the most missing entries.")
    
    # 计算并可视化缺失值 / Calculate and visualize missing values
    missing_values = raw_df.isnull().sum()
    missing_values = missing_values[missing_values > 0].sort_values(ascending=False)
    
    if not missing_values.empty:
        fig = px.bar(
            x=missing_values.head(15).index,
            y=missing_values.head(15).values,
            title="原始数据中缺失值最多的Top 15列 / Top 15 Columns with Most Missing Values in Raw Data",
            labels={'x': '列名 / Column Name', 'y': '缺失值数量 / Number of Missing Values'}
        )
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("原始数据中没有发现缺失值。 / No missing values found in the raw data.")

    st.subheader("2. 清洗策略与执行 / 2. Cleaning Strategy and Execution")
    st.markdown("""
    我们的清洗策略旨在最大限度地保留有效数据，同时保证分析的准确性：
    Our cleaning strategy aims to maximize data retention while ensuring analytical accuracy:

    - **删除行 / Row Deletion**: 删除了球员关键身份信息（如 `Nation`, `Pos`, `Age`）缺失的记录，因为这些记录无法用于有效分析。 / Records with missing key player identity information (e.g., `Nation`, `Pos`, `Age`) were deleted as they are not viable for effective analysis.
    - **填充0 / Filling with Zeros**:
        - **个人奖项 (如 `Ballon d or`) / Individual Awards (e.g., `Ballon d or`)**: 缺失值（NaN）意味着球员未获得该奖项，因此用 `0` 填充是合理的。 / A missing value (NaN) implies the player did not win the award, so filling with `0` is appropriate.
        - **表现数据 (如 `Gls`, `Ast`, `xG`) / Performance Stats (e.g., `Gls`, `Ast`, `xG`)**: 缺失通常意味着该球员未上场或该项数据为0。我们也用 `0` 填充。对于早期赛季不存在的高级指标（如xG），这确保了计算的统一性。/ Missing values usually mean the player did not play or the stat was 0. We also fill these with `0`. For advanced metrics (like xG) that did not exist in earlier seasons, this ensures computational consistency.
    """)
    
    st.subheader("3. 清洗后数据样本 / 3. Cleaned Data Sample")
    st.caption("经过处理后，大部分 `NaN` 值已被 `0` 替换，数据变得更加规整，可以用于后续的计算和分析。 / After processing, most `NaN` values have been replaced with `0`, making the data cleaner and ready for subsequent calculation and analysis.")
    st.dataframe(df.head(10))


# --- 第三个标签页：特征工程 / Tab 3: Feature Engineering ---
with tab3:
    st.subheader("新特征的创建 / Creating New Features")
    st.markdown("""
    为了从不同维度讲述足球演变的故事，我们基于原始数据创建了几个新的特征列（Feature Engineering）：
    To tell the story of football's evolution from different angles, we created several new feature columns based on the original data (Feature Engineering):
    """)
    
    st.markdown("""
    - **`Era` (时代 / Era)**
      - **目的 / Purpose**: 便于进行跨时代的宏观对比。 / To facilitate macro-level comparisons across different eras.
      - **方法 / Method**: 根据 `Season` 列，将赛季划分为 '1990s', '2000s', '2010s', '2020s' 四个时期。 / Based on the `Season` column, seasons are categorized into four periods: '1990s', '2000s', '2010s', '2020s'.
    
    - **`Main Position` (主位置 / Main Position)**
      - **目的 / Purpose**: 简化球员位置分析。 / To simplify player position analysis.
      - **方法 / Method**: 从可能包含多个位置的 `Pos` 列（例如 'FW,MF'）中提取第一个作为球员的主要位置（'FW'）。 / Extracts the first position from the `Pos` column (which can contain multiple positions, e.g., 'FW,MF') to serve as the player's main position ('FW').
      
    - **`Goal Contribution per 90` (每90分钟进球贡献)**
      - **目的 / Purpose**: 更公平地衡量球员的进攻效率，排除上场时间不同的影响。 / To more fairly measure a player's offensive efficiency by normalizing for different playing times.
      - **方法 / Method**: `(Gls + Ast) / 90s`
    """)
    
    st.subheader("包含新特征的数据样本 / Data Sample with New Features")
    st.caption("下面是添加了新特征列后的数据，注意 `Era` 和 `Main Position` 列。 / Below is the data with new feature columns added. Note the `Era` and `Main Position` columns.")
    st.dataframe(df[[
        'Player', 'Season', 'Pos', 'Main Position', 'Era', '90s', 'Gls', 'Ast', 'Goal Contribution per 90'
    ]].head(10))


# --- 第四个标签页：来源与局限性 / Tab 4: Source & Limitations ---
with tab4:
    st.subheader("数据来源 / Data Source")
    st.markdown("""
    本项目数据来源于 [Kaggle Dataset: Football Players Stats 1992-2025](https://www.kaggle.com/datasets/vivovinco/football-players-stats-19922025). 
    它聚合了来自 [FBref](https://fbref.com/) 的公开数据，覆盖了1992年至2026年期间，欧洲五大联赛（英超、西甲、意甲、德甲、法甲）的球员赛季表现。
    
    The data for this project comes from the [Kaggle Dataset: Football Players Stats 1992-2025](https://www.kaggle.com/datasets/vivovinco/football-players-stats-19922025). 
    It aggregates public data from [FBref](https://fbref.com/) and covers player season performances in Europe's top five leagues (Premier League, La Liga, Serie A, Bundesliga, Ligue 1) from 1992 to 2026.
    """)
    
    st.subheader("分析的潜在局限性 / Potential Limitations of the Analysis")
    st.warning("""
    在使用本仪表盘时，请注意以下几点：
    When using this dashboard, please be aware of the following points:

    - **高级指标的可用性 / Availability of Advanced Metrics**: 预期进球（xG）、预期助攻（xA）等高级数据指标在早期赛季（大约2017-18赛季之前）是不可用的。在本数据集中，这些缺失值被填充为0，这可能导致涉及这些指标的跨时代对比出现偏差。/ Advanced metrics like Expected Goals (xG) and Expected Assists (xA) are unavailable for earlier seasons (before approximately the 2017-18 season). In this dataset, these missing values are filled with 0, which may skew cross-era comparisons involving these metrics.
    - **球员位置的简化 / Simplification of Player Positions**: 我们提取了球员的第一个注册位置作为其“主位置”，这可能无法完全反映球员在场上的实际多功能性。/ We extract the first listed position as the player's "main position," which may not fully reflect a player's on-field versatility.
    - **数据定义的变化 / Changes in Data Definitions**: 某些统计指标的定义可能在过去30年中发生过微小变化，这可能会对长期趋势分析产生细微影响。/ The definitions of some statistical metrics may have slightly changed over the past 30 years, which could have a subtle impact on long-term trend analysis.
    - **国家代码映射 / Country Code Mapping**: 用于生成世界地图的国家三位字母代码（ISO Alpha-3）是手动映射的，可能未覆盖所有国家。/ The three-letter country codes (ISO Alpha-3) used to generate the world map were manually mapped and may not cover all countries.
    """)
