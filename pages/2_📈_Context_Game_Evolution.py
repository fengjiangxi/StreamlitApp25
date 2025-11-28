# pages/2_📈_Context_Game_Evolution.py

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from utils import add_global_filters # 1. 导入 / Import

# --- 1. 页面配置 / Page Configuration ---
st.set_page_config(page_title="比赛战术演变 / Game Tactical Evolution", page_icon="📈", layout="wide")

# --- 调用全局侧边栏函数 / Call global sidebar function ---
add_global_filters() # 2. 调用 / Call

# --- 2. 页面标题和简介 / Page Title and Introduction ---
st.title("📈 时代脉搏：足球战术风格的深层演变 / Pulse of the Times: A Deep Dive into Football's Tactical Evolution")

# --- 3. 数据加载与准备 / Data Loading and Preparation ---
# 3. 确保从session_state获取数据 / Ensure data is retrieved from session_state
if 'filtered_df' not in st.session_state or st.session_state.filtered_df.empty:
    st.error("⚠️ 数据加载失败。请返回主页，或调整筛选器。 / ⚠️ Data loading failed. Please return to the homepage or adjust the filters.")
    st.stop()

df = st.session_state.filtered_df
MODERN_STATS_START_SEASON = '2017-2018'

# --- 核心计算：一次性聚合赛季数据 / Core Calculation: Aggregate seasonal data at once ---
# 聚合所有需要的原始计数 / Aggregate all necessary raw counts
agg_dict = {
    '90s': ('90s', 'sum'), 'Gls': ('Gls', 'sum'), 'Ast': ('Ast', 'sum'),
    'Sh': ('Sh', 'sum'), 'xG': ('xG', 'sum'), 'xA': ('xA', 'sum'),
    'SCA': ('SCA', 'sum'), 'PrgP': ('PrgP', 'sum'), 'PrgC': ('PrgC', 'sum'),
    'Tkl': ('Tkl', 'sum'), 'Int': ('Int', 'sum'), 'Clr': ('Clr', 'sum'),
    'Fls': ('Fls', 'sum'),
    'Cmp': ('Cmp', 'sum'), 'Att': ('Att', 'sum'),
}
existing_agg_cols = {k: v for k, v in agg_dict.items() if v[0] in df.columns}
season_stats = df.groupby('Season').agg(**existing_agg_cols).reset_index()

# 计算每90分钟的平均值 (p90) / Calculate per 90 minutes averages (p90)
cols_to_process = [col for col in season_stats.columns if col not in ['Season', '90s', 'Cmp', 'Att']]
for col in cols_to_process:
    season_stats[f'avg_{col}_p90'] = season_stats.apply(
        lambda row: row[col] / row['90s'] if row['90s'] > 0 else 0, axis=1)

# 计算每个赛季的传球成功率 (avg_Cmp%)，为自由探索工具做准备 / Calculate pass completion percentage for each season
if 'Cmp' in season_stats and 'Att' in season_stats:
    season_stats['avg_Cmp%'] = season_stats.apply(
        lambda row: (row['Cmp'] / row['Att']) * 100 if row['Att'] > 0 else 0, axis=1)

# --- 4. 关键指标概览 (KPIs) / Key Indicator Overview (KPIs) ---
st.markdown("### 📊 宏观指标概览 / Macro Indicator Overview")
col1, col2 = st.columns(2)

with col1:
    st.subheader("长期趋势指标 (跨时代对比) / Long-Term Trend Indicators")
    total_90s = season_stats['90s'].sum()
    if total_90s > 0:
        st.metric(label="场均进球 (所有赛季) / Goals per Game (All Seasons)", value=f"{season_stats['Gls'].sum() / total_90s:.2f}")
        st.metric(label="场均射门 (所有赛季) / Shots per Game (All Seasons)", value=f"{season_stats['Sh'].sum() / total_90s:.2f}")

with col2:
    st.subheader(f"现代战术指标 (自 {MODERN_STATS_START_SEASON} 赛季) / Modern Tactical Indicators (Since {MODERN_STATS_START_SEASON})")
    df_modern = season_stats[season_stats['Season'] >= MODERN_STATS_START_SEASON]
    total_90s_modern = df_modern['90s'].sum()
    if not df_modern.empty and total_90s_modern > 0:
        xg_p90 = df_modern['xG'].sum() / total_90s_modern if 'xG' in df_modern else 0
        sca_p90 = df_modern['SCA'].sum() / total_90s_modern if 'SCA' in df_modern else 0
        prgp_p90 = df_modern['PrgP'].sum() / total_90s_modern if 'PrgP' in df_modern else 0
        
        st.metric(label="场均预期进球(xG) / Avg Expected Goals (xG) p90", value=f"{xg_p90:.2f}", help="衡量创造出的射门机会的质量 / Measures the quality of scoring chances created.")
        st.metric(label="场均射门创造行为(SCA) / Avg Shot-Creating Actions (SCA) p90", value=f"{sca_p90:.2f}", help="导致射门的两次进攻动作 / The two offensive actions directly leading to a shot.")
        st.metric(label="场均渐进式传球(PrgP) / Avg Progressive Passes (PrgP) p90", value=f"{prgp_p90:.2f}", help="显著将球向前推进的传球 / Passes that significantly advance the ball towards the opponent's goal.")
    else:
        st.info("无现代数据可供展示。 / No modern data to display.")
        
st.divider()

# --- 5. 分析一：比赛强度演变 / Analysis 1: Evolution of Match Intensity ---
st.markdown(f"### ⚡️ 分析一：比赛强度演变 / Analysis 1: Evolution of Match Intensity (Since {MODERN_STATS_START_SEASON})")
st.markdown("""
“高位压迫”、“快速攻防转换”是现代足球的标签。但比赛的总体“激烈程度”真的在增加吗？
我们定义一个**“比赛激烈指数”**，通过综合对比**进攻性行为**和**防守性行为（包含身体对抗）**的总量来观察比赛节奏的变化。

"High press" and "fast transitions" are hallmarks of modern football. But is the overall "intensity" of the game truly increasing?
We define a **"Match Intensity Index"** by comparing the total volume of **Attacking Actions** and **Defensive Actions (including fouls)** to observe the change in game rhythm.

- **进攻性行为 / Attacking Actions**: 射门(Sh) + 渐进式传球(PrgP) + 渐进式盘带(PrgC)
- **防守性行为 / Defensive Actions**: 铲抢(Tkl) + 拦截(Int) + **犯规(Fls)**
"""
)

modern_metrics_intensity = ['avg_Sh_p90', 'avg_PrgP_p90', 'avg_PrgC_p90', 'avg_Tkl_p90', 'avg_Int_p90', 'avg_Fls_p90']
if all(m in season_stats.columns for m in modern_metrics_intensity):
    df_intensity = season_stats[season_stats['Season'] >= MODERN_STATS_START_SEASON].copy()
    if not df_intensity.empty:
        df_intensity['Attacking Actions'] = df_intensity['avg_Sh_p90'] + df_intensity['avg_PrgP_p90'] + df_intensity['avg_PrgC_p90']
        df_intensity['Defensive Actions'] = df_intensity['avg_Tkl_p90'] + df_intensity['avg_Int_p90'] + df_intensity['avg_Fls_p90']

        fig_intensity = make_subplots(specs=[[{"secondary_y": True}]])
        fig_intensity.add_trace(go.Bar(x=df_intensity['Season'], y=df_intensity['Attacking Actions'], name='场均进攻行为 / Avg Attacking Actions', marker_color='crimson'), secondary_y=False,)
        fig_intensity.add_trace(go.Scatter(x=df_intensity['Season'], y=df_intensity['Defensive Actions'], name='场均防守行为 / Avg Defensive Actions (incl. Fouls)', mode='lines+markers', line=dict(color='royalblue', width=3)), secondary_y=True,)
        fig_intensity.update_layout(title_text='比赛激烈指数：进攻 vs 防守行为 / Match Intensity: Attacking vs. Defensive Actions', title_x=0.5, xaxis_title='赛季 / Season', legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        fig_intensity.update_yaxes(title_text="<b>进攻行为 / Attacking Actions</b> (per 90 min)", secondary_y=False, color='crimson')
        fig_intensity.update_yaxes(title_text="<b>防守行为 / Defensive Actions</b> (per 90 min)", secondary_y=True, color='royalblue')
        st.plotly_chart(fig_intensity, use_container_width=True)
    else:
        st.warning(f"当前筛选范围无 {MODERN_STATS_START_SEASON} 之后的数据，无法生成比赛强度图。/ No data available after {MODERN_STATS_START_SEASON} in the current selection to generate the intensity chart.")
else:
    st.warning(f"缺少分析比赛强度所需的高阶数据 (如 PrgP, Tkl, Fls 等)。/ Missing advanced data (e.g., PrgP, Tkl, Fls) required for match intensity analysis.")

st.divider()

# --- 6. 分析二：进攻效率分析 / Analysis 2: Attacking Efficiency ---
st.markdown(f"### 🎯 分析二：进攻效率 - 预期与现实 / Analysis 2: Attacking Efficiency - Expectation vs. Reality (Since {MODERN_STATS_START_SEASON})")
st.markdown("""
创造机会和把握机会是两回事。这张图对比了每个赛季的**场均预期进球(xG)**和**场均实际进球**，是衡量联赛整体“终结能力”的黄金标准。

Creating chances and converting them are two different things. This chart compares the **average Expected Goals (xG) per game** with the **average actual Goals per game** for each season, serving as a gold standard for measuring a league's overall "finishing ability."

- **点在对角线下方 / Dot below the diagonal line**: 意味着联赛整体终结能力**低于**机会质量 (整体“吐饼”)。/ Indicates the league's finishing ability is **lower** than the quality of chances created (overall underperformance).
- **点在对角线上方 / Dot above the diagonal line**: 意味着联赛整体终结能力**高于**机会质量 (神仙球频出)。/ Indicates the league's finishing ability is **higher** than the quality of chances created (frequent 'worldies').
""")
if 'avg_xG_p90' in season_stats.columns and 'avg_Gls_p90' in season_stats.columns:
    df_for_xg_plot = season_stats[season_stats['Season'] >= MODERN_STATS_START_SEASON].copy()
    if not df_for_xg_plot.empty:
        min_val = min(df_for_xg_plot['avg_xG_p90'].min(), df_for_xg_plot['avg_Gls_p90'].min()) * 0.9
        max_val = max(df_for_xg_plot['avg_xG_p90'].max(), df_for_xg_plot['avg_Gls_p90'].max()) * 1.1

        fig_quality = px.scatter(
            df_for_xg_plot.sort_values('Season'), x='avg_xG_p90', y='avg_Gls_p90',
            animation_frame='Season', animation_group='Season', range_x=[min_val, max_val], range_y=[min_val, max_val],
            title="赛季进攻效率：预期进球 vs 实际进球 / Seasonal Attacking Efficiency: xG vs. Actual Goals",
            labels={'avg_xG_p90': '场均预期进球 (xG) / Avg xG per Game', 'avg_Gls_p90': '场均实际进球 / Avg Actual Goals per Game'}, text='Season'
        )
        fig_quality.add_shape(type='line', x0=min_val, y0=min_val, x1=max_val, y1=max_val,
                              line=dict(color='grey', width=2, dash='dash'), name='xG = Gls')
        fig_quality.update_traces(textposition='top center', marker=dict(size=12))
        fig_quality.update_layout(height=600, title_x=0.5)
        st.plotly_chart(fig_quality, use_container_width=True)
else:
    st.warning("缺少“预期进球(xG)”数据，无法生成进攻效率分析图。/ Missing 'Expected Goals (xG)' data, cannot generate the attacking efficiency chart.")

st.divider()

# --- 7. 自由探索工具 / Free Exploration Tool ---
st.markdown("### 🔍 自由探索：自定义指标趋势 / Free Exploration: Custom Metric Trends")
st.markdown("如果您想对比其他特定指标，可以使用下面的工具自由组合，观察它们的长期演变趋势。/ If you want to compare other specific metrics, use the tool below to freely combine them and observe their long-term evolution.")
metric_options = {
    '场均进球 / Avg Goals p90': 'avg_Gls_p90', '场均助攻 / Avg Assists p90': 'avg_Ast_p90', '场均射门 / Avg Shots p90': 'avg_Sh_p90',
    '传球成功率 / Pass Completion %': 'avg_Cmp%', '场均预期进球 (xG) / Avg xG p90': 'avg_xG_p90', '场均预期助攻 (xA) / Avg xA p90': 'avg_xA_p90',
    '场均射门创造行为 / Avg SCA p90': 'avg_SCA_p90', '场均渐进式传球 / Avg PrgP p90': 'avg_PrgP_p90', '场均渐进式盘带 / Avg PrgC p90': 'avg_PrgC_p90',
    '场均铲抢 / Avg Tackles p90': 'avg_Tkl_p90', '场均拦截 / Avg Interceptions p90': 'avg_Int_p90', '场均解围 / Avg Clearances p90': 'avg_Clr_p90', '场均犯规 / Avg Fouls p90': 'avg_Fls_p90'
}
available_metrics = {label: col for label, col in metric_options.items() if col in season_stats.columns}
modern_metric_labels = [
    '场均预期进球 (xG) / Avg xG p90', '场均预期助攻 (xA) / Avg xA p90', '场均射门创造行为 / Avg SCA p90', '场均渐进式传球 / Avg PrgP p90',
    '场均渐进式盘带 / Avg PrgC p90', '场均铲抢 / Avg Tackles p90', '场均拦截 / Avg Interceptions p90', '场均解围 / Avg Clearances p90', '场均犯规 / Avg Fouls p90'
]

selected_metrics_labels = st.multiselect(
    '选择您想观察的指标: / Select metrics to observe:', options=list(available_metrics.keys()), default=['场均进球 / Avg Goals p90', '场均射门 / Avg Shots p90'])

if selected_metrics_labels:
    if any(label in modern_metric_labels for label in selected_metrics_labels):
        st.info(f"ℹ️ **请注意 / Please Note**: Your selection includes modern stats (e.g., xG, Tkl), which are available from the **{MODERN_STATS_START_SEASON}** season. In the chart, lines for these metrics will start from that season.")

    selected_cols = [available_metrics[label] for label in selected_metrics_labels]
    
    plot_df = season_stats[['Season'] + selected_cols].copy()
    clean_selected_cols = [col for col in selected_cols if col in plot_df.columns and not (plot_df[col].isnull().all() or (plot_df[col] == 0).all())]

    if clean_selected_cols:
        plot_df_final = plot_df[['Season'] + clean_selected_cols]
        fig_trends = px.line(plot_df_final, x='Season', y=clean_selected_cols, title="自定义指标演变趋势 / Custom Metric Evolution Trends", markers=True)
        new_names = {col: label for label, col in available_metrics.items()}
        fig_trends.for_each_trace(lambda t: t.update(name=new_names.get(t.name, t.name)))
        fig_trends.update_layout(height=500, title_x=0.5, xaxis_tickangle=-45, yaxis_title='平均值 / Average Value', legend_title_text='指标 / Metrics')
        st.plotly_chart(fig_trends, use_container_width=True)
    elif selected_metrics_labels:
        st.warning("您选择的指标在当前数据范围内没有有效数据，无法绘制图表。 / The selected metrics have no valid data in the current range and cannot be plotted.")

