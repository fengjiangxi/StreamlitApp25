import streamlit as st
import plotly.express as px
import pandas as pd
from utils import add_global_filters  # <-- 新增：导入全局筛选器函数 / NEW: Import global filter function

# --- 页面配置 / Page Configuration ---
st.set_page_config(page_title="球员角色演变 / Player Role Evolution", page_icon="⚽", layout="wide")

# --- 调用全局侧边栏 / Call Global Sidebar ---
add_global_filters()  # <-- 新增：在页面上渲染全局筛选器 / NEW: Render global filters on the page

# --- 常量定义 / Constants Definition ---
ERA_ORDER = ['1990s', '2000s', '2010s', '2020s']

# 优化：只选择在所有时代都有可靠数据的指标进行跨时代比较
# 移除了 'PrgP' (向前推进传球)，因为它在2017年前没有被统计，会造成错误的对比
# Optimization: Select only metrics with reliable data across all eras for cross-era comparison.
# 'PrgP' (Progressive Passes) is removed because it was not tracked before 2017 and would cause misleading comparisons.
OFFENSIVE_METRICS = {
    'Ast': 'avg_assists_per_90',
    'KP': 'avg_key_passes_per_90'
}
METRICS_TO_PLOT = list(OFFENSIVE_METRICS.values())
COLOR_SEQUENCE = ["#002D62", "#005E9C", "#0096C7", "#30B1C2"]
PLOT_LABELS = {'Era': '时代 / Era', 'value': '平均值 (每90分钟) / Average (per 90 min)', 'variable': '进攻贡献类型 / Offensive Contribution Type'}


def calculate_and_plot_trends(df: pd.DataFrame, group_by: list, title: str, color: str = None) -> (px.bar, None):
    """
    计算进攻贡献指标并生成分组条形图。
    Calculates offensive contribution metrics and generates a grouped bar chart.
    """
    if df.empty:
        return None

    # 确保所需列存在 / Ensure required columns exist
    cols_to_sum = [col for col in list(OFFENSIVE_METRICS.keys()) + ['90s'] if col in df.columns]
    if '90s' not in cols_to_sum:
        return None # 无法计算 p90 指标 / Cannot calculate p90 metrics

    era_stats = df.groupby(group_by)[cols_to_sum].sum().reset_index()

    era_stats = era_stats[era_stats['90s'] > 0].copy()
    if era_stats.empty:
        return None

    for original_col, new_col_name in OFFENSIVE_METRICS.items():
        if original_col in era_stats.columns:
            era_stats[new_col_name] = era_stats[original_col] / era_stats['90s']

    era_stats['Era'] = pd.Categorical(era_stats['Era'], categories=ERA_ORDER, ordered=True)
    era_stats = era_stats.sort_values('Era')

    # 仅绘制实际计算出的指标 / Only plot metrics that were actually calculated
    metrics_to_plot_now = [val for val in METRICS_TO_PLOT if val in era_stats.columns]
    if not metrics_to_plot_now:
        return None
        
    fig = px.bar(
        era_stats,
        x='Era',
        y=metrics_to_plot_now,
        barmode='group',
        title=title,
        labels=PLOT_LABELS,
        color=color,
        color_discrete_sequence=COLOR_SEQUENCE if not color else None
    )
    fig.update_layout(legend_title_text=color if color else PLOT_LABELS.get('variable'))
    
    return fig

# --- Streamlit 应用布局 / Streamlit App Layout ---
st.title("⚽ 重新定义位置：从“后卫”到“翼卫” / Redefining Positions: From 'Defender' to 'Wing-back'")
st.markdown("现代足球的一个显著特征是位置界限的模糊化。过去的后卫只需防守，现在他们是球队进攻的发起点。数据是否支持这一观点？ / A key feature of modern football is the blurring of positional boundaries. In the past, a defender's job was just to defend; now, they often initiate attacks. Does the data support this view?")

# --- 新增内容：关于数据严谨性的说明 / NEW: Note on Analytical Rigor ---
st.info("""
**🔍 分析的严谨性说明 / A Note on Analytical Rigor**

为了保证跨时代比较的公平性，本页面的图表**仅选用在所有时代（1990s至今）都有可靠记录的传统进攻指标**，如 `助攻 (Assists)` 和 `关键传球 (Key Passes)`。
To ensure a fair cross-era comparison, the charts on this page **only use traditional offensive metrics that have been reliably recorded across all eras (1990s to present)**, such as `Assists` and `Key Passes`.

像 `预期进球 (xG)`、`向前推进传球 (PrgP)` 等更现代的指标大约从2017年才开始被系统性统计。若将它们用于跨时代对比，会因早期数据缺失而产生“人造的增长”假象，从而得出不准确的结论。因此，我们在本次宏观趋势分析中排除了这些现代指标。
More modern metrics like `Expected Goals (xG)` and `Progressive Passes (PrgP)` have only been systematically tracked since around 2017. Using them for cross-era comparisons would create an "artificial growth" illusion due to missing early data, leading to inaccurate conclusions. Therefore, we have excluded these modern metrics from this macro-trend analysis.
""")

# --- 数据检查 / Data Check ---
# 现在我们从 st.session_state 获取 filtered_df / Now we get filtered_df from st.session_state
if 'filtered_df' not in st.session_state or st.session_state.filtered_df.empty:
    st.warning("当前筛选条件下无数据，请调整侧边栏筛选器。 / No data available for the current filters. Please adjust the sidebar filters.")
    st.stop()

filtered_df = st.session_state.filtered_df

# --- 图表 1：所有位置的进攻贡献对比 / Chart 1: Offensive Contribution by Position ---
st.markdown("### 📊 分组条形图：不同位置球员的创造力对比 / Grouped Bar Chart: Creativity Comparison by Player Position")

fig_all_positions = calculate_and_plot_trends(
    df=filtered_df,
    group_by=['Era', 'Main Position'],
    title="各时代不同位置球员的进攻创造力对比 / Offensive Creativity by Position Across Eras",
    color='Main Position'
)

if fig_all_positions:
    st.plotly_chart(fig_all_positions, use_container_width=True)
    
    with st.expander("ℹ️ 点击查看图表数值的详细说明 / Click for a detailed explanation of the chart values"):
        st.markdown("""
        #### 图表数据解读：这些数值代表什么？ / Interpreting the Chart: What do these numbers mean?
        
        图表中的每个柱子代表了特定群体在球场上**平均每打满一场比赛（90分钟）的进攻贡献**。
        Each bar in the chart represents the **average offensive contribution per full match (90 minutes)** for a specific group.
        - **`avg_assists_per_90` (每90分钟平均助攻 / Avg. Assists per 90)**：衡量球员直接创造进球的能力。 / Measures a player's ability to directly create goals.
        - **`avg_key_passes_per_90` (每90分钟平均关键传球 / Avg. Key Passes per 90)**：衡量球员为队友创造射门机会的能力。 / Measures a player's ability to create shooting opportunities for teammates.

        #### 📈 计算方法：如何保证比较的公平性？ / Calculation Method: How do we ensure a fair comparison?
        
        我们采用**加权平均**方法：`每90分钟平均值 = (群体总数据) / (群体总出场时间)`。这能有效消除出场时间差异带来的偏差，更准确地反映群体的平均水平。
        We use a **weighted average** method: `Average per 90 = (Group's Total Stat) / (Group's Total Minutes Played / 90)`. This effectively eliminates bias from varying playing times and more accurately reflects the group's average performance level.
        """)
else:
    st.warning("当前筛选条件下无有效数据，无法展示此图表。 / No valid data to display this chart under the current filter settings.")

# --- 叙事与分析 / Narrative and Analysis ---
st.markdown("""
### 分析观察 / Analysis & Observations
在现代足球中，传统后卫已经不再是仅仅专注于防守，而是逐渐演化为**进攻的参与者**。通过分析我们发现，尤其是在 2010s 和 2020s，**后卫（DF）** 的助攻和关键传球的平均值有显著提升。
In modern football, traditional defenders are no longer just focused on defending but have evolved into **active participants in the attack**. Our analysis reveals that, especially in the 2010s and 2020s, the average assists and key passes for **Defenders (DF)** have significantly increased.

- **"1990s" 与 "2020s" 的对比 / "1990s" vs. "2020s" Comparison:**
    - 2020s后卫的场均助攻和关键传球数据高于1990s，表明防守型球员在当今足球体系中承担了更多的创造性任务。/ The per-90-minute stats for assists and key passes for defenders in the 2020s are higher than in the 1990s, indicating that defensive players are taking on more creative responsibilities in today's game.
- **位置的演变 / Evolution of Positions:**
    - 中场 (MF) 依然是创造机会的关键节点。/ Midfielders (MF) remain the primary hub for chance creation.
    - 前锋 (FW) 作为进攻终结者，同样在为队友创造机会方面保持着高水平。/ Forwards (FW), as finishers, also maintain a high level of contribution in creating chances for their teammates.

### 未来影响 / Future Impact
这种趋势意味着，**现代足球对“全能球员”需求增大**，越来越多人需要在攻防两端都做出贡献。
This trend implies a **growing demand for "all-around players" in modern football**, with more individuals expected to contribute at both ends of the pitch.
""")

# --- 图表 2：特定位置的深入探索 / Chart 2: Deep Dive into a Specific Position ---
st.markdown("### 📌 深入探索“球员位置”变化 / Deep Dive into 'Player Position' Evolution")
st.markdown("选择一个位置，聚焦分析其在不同时代的进攻创造力演变趋势： / Select a position to focus on its evolving offensive creativity across different eras:")

pos_options = sorted(filtered_df['Main Position'].unique())
selected_pos = st.selectbox("选择位置进行深入分析 / Select a position for in-depth analysis", pos_options)

if selected_pos:
    pos_specific_df = filtered_df[filtered_df['Main Position'] == selected_pos]
    
    fig_specific_pos = calculate_and_plot_trends(
        df=pos_specific_df,
        group_by=['Era'],
        title=f"{selected_pos} 球员的进攻创造力趋势 / Offensive Creativity Trend for {selected_pos} Players"
    )

    if fig_specific_pos:
        st.plotly_chart(fig_specific_pos, use_container_width=True)
    else:
        st.warning(f"在当前筛选条件下，位置 '{selected_pos}' 无足够数据进行展示。 / Not enough data to display for position '{selected_pos}' with the current filters.")
else:
    st.info("请从上方选择一个位置以查看详细分析。 / Please select a position from above to see the detailed analysis.")

