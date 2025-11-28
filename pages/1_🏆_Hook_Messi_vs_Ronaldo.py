# pages/1_🏆_Hook_Messi_vs_Ronaldo.py
import streamlit as st
import plotly.express as px
import pandas as pd
# 导入新创建的函数 / Import newly created functions
from utils import add_global_filters

# --- 页面配置 / Page Configuration ---
st.set_page_config(page_title="绝代双骄 / The G.O.A.T. Debate", page_icon="🏆", layout="wide")

# --- 调用全局侧边栏函数 / Call Global Sidebar Function ---
# 这一行代码至关重要，它会在这个页面上渲染侧边栏
# This line is crucial as it renders the sidebar on this page
add_global_filters()

# --- 页面标题和简介 / Page Title and Introduction ---
st.title("🏆 绝代双骄：史诗对决 / The G.O.A.T. Debate: An Epic Rivalry")


# --- 数据加载与检查 / Data Loading and Check ---
# 现在我们直接从 session_state 获取 filtered_df 即可
# Now we can directly get filtered_df from session_state
if 'filtered_df' not in st.session_state or st.session_state.filtered_df.empty:
    st.warning("当前筛选条件下无数据，请调整侧边栏筛选器。 / No data available for the current filter settings. Please adjust the filters in the sidebar.")
    st.stop()

df = st.session_state.filtered_df

# --- 4. 球员选择 / Player Selection ---
st.markdown("### 🔍 选择球员进行对比 / Select Players for Comparison")
# 球员列表应来自当前筛选范围内的球员
# The player list should come from the players within the current filtered range
all_players = sorted(df['Player'].unique())

# 检查梅西和C罗是否在当前筛选结果中，以设置智能默认值
# Check if Messi and Ronaldo are in the current filtered results to set smart defaults
default_selection = []
if 'Lionel Messi' in all_players:
    default_selection.append('Lionel Messi')
if 'Cristiano Ronaldo' in all_players:
    default_selection.append('Cristiano Ronaldo')

selected_players = st.multiselect(
    '从当前筛选范围内选择球员进行对比: / Select players to compare from the current filtered range:',
    options=all_players,
    default=default_selection
)

# 如果未选择任何球员，则提示并终止执行
# If no players are selected, show a warning and stop execution
if not selected_players:
    st.warning("请至少选择一名球员以查看数据。 / Please select at least one player to view the data.")
    st.stop()

# --- 5. 个人荣誉对比模块 / Personal Honors Comparison Module ---
st.markdown("### 🏆 个人荣誉殿堂 / Hall of Honors (Based on current filters)")

# 定义奖项列名和其中文显示名称
# Define award column names and their display names
award_cols_map = {
    'Ballon d or': "金球奖 / Ballon d'Or",
    'European Golden Shoe': '欧洲金靴奖 / European Golden Shoe',
    'The Best FIFA Mens Player': "世界足球先生 / The Best FIFA Men's Player",
    'UEFA Best Player': '欧足联最佳球员 / UEFA Best Player',
    'League Won': '联赛冠军 / League Titles',
    'UCL_Won': '欧冠冠军 / UCL Titles'
}
# 检查数据集中实际存在的奖项列
# Check for existing award columns in the dataset
existing_award_cols = [col for col in award_cols_map.keys() if col in df.columns]

if not existing_award_cols:
    st.info("当前数据集中未包含个人荣誉相关数据。/ Personal honor data is not available in the current dataset.")
else:
    # 筛选出所选球员的数据
    # Filter data for the selected players
    awards_df = df[df['Player'].isin(selected_players)]
    # 按球员分组并加总荣誉。由于df已经是filtered_df，这里的总和就是筛选范围内的总和
    # Group by player and sum the honors. Since df is already filtered_df, this sum is for the filtered range.
    career_awards = awards_df.groupby('Player')[existing_award_cols].sum()
    career_awards.rename(columns=award_cols_map, inplace=True)
    # 转换为整数以美化显示
    # Convert to integer for better display
    for col in career_awards.columns:
        career_awards[col] = career_awards[col].astype(int)
    
    st.dataframe(career_awards.T.style.format("{:}"), use_container_width=True)
    st.caption("注：数据为您在侧边栏筛选的赛季/联赛范围内的累计荣誉。 / Note: Data reflects cumulative honors within the season/league range you selected in the sidebar.")


# --- 6. 赛季表现图表对比 / Seasonal Performance Chart Comparison ---
st.markdown("### 📈 赛季数据对比 / Seasonal Performance Comparison (Based on current filters)")

# 定义可供选择的对比指标
# Define selectable metrics for comparison
metric_options = {
    '联赛进球数 / League Goals': 'Gls',
    '联赛助攻数 / League Assists': 'Ast',
    '进球+助攻 / Goals + Assists': 'G+A',
    '预期进球 (xG) / Expected Goals (xG)': 'xG',
    '预期助攻 (xA) / Expected Assists (xA)': 'xA',
    '每90分钟射门 / Shots per 90': 'Sh/90',
    '每90分钟射门创造行为 / Shot-Creating Actions per 90': 'SCA90',
    '渐进式传球 / Progressive Passes': 'PrgP',
    '渐进式盘带 / Progressive Carries': 'PrgC'
}
# 过滤出数据集中实际存在的指标
# Filter for metrics that actually exist in the dataset
available_metrics = {label: col for label, col in metric_options.items() if col in df.columns}

advanced_metrics_labels = [
    '预期进球 (xG) / Expected Goals (xG)', '预期助攻 (xA) / Expected Assists (xA)', '每90分钟射门 / Shots per 90',
    '每90分钟射门创造行为 / Shot-Creating Actions per 90', '渐进式传球 / Progressive Passes', '渐进式盘带 / Progressive Carries'
]
advanced_stats_start_season = '2016-2017'


selected_metric_label = st.selectbox(
    '选择比较指标: / Select a metric to compare:',
    options=list(available_metrics.keys()),
    index=0
)
selected_metric = available_metrics[selected_metric_label]

# 筛选出用于绘图的球员数据
# Filter player data for plotting
player_df = df[df['Player'].isin(selected_players)]

# 创建一个副本用于绘图
# Create a copy for plotting
df_for_plot = player_df.copy()

# 检查用户选择的是否为高阶指标，并给出相应提示
# Check if the user selected an advanced metric and provide a note
if selected_metric_label in advanced_metrics_labels:
    st.info(f"ℹ️ 请注意 / Please Note: **{selected_metric_label}** is an advanced stat, primarily available from the **{advanced_stats_start_season}** season in our dataset. The chart will only show data from that season onwards.")
    df_for_plot = df_for_plot[df_for_plot['Season'] >= advanced_stats_start_season]

# 检查筛选后是否还有数据
# Check if there's any data left after filtering
if df_for_plot.empty:
    st.warning(f"在所选的时间范围内，没有关于 **{selected_metric_label}** 的数据可供显示。 / No data available for **{selected_metric_label}** within the selected time range.")
else:
    # 按赛季排序，确保折线图按时间顺序连接数据点
    # Sort by season to ensure the line chart connects points chronologically
    df_for_plot = df_for_plot.sort_values('Season')

    # 使用 Plotly Express 生成折线图
    # Generate line chart using Plotly Express
    fig = px.line(
        df_for_plot,
        x='Season',
        y=selected_metric,
        color='Player',
        markers=True,
        title=f"{' vs '.join(selected_players)} - {selected_metric_label} 赛季表现 / Seasonal Performance",
        labels={'Season': '赛季 / Season', selected_metric: selected_metric_label, 'Player': '球员 / Player'},
        hover_data={'Player': True, 'Season': True, selected_metric: ':.2f', 'Squad': True, 'League': True}
    )

    # 美化图表布局
    # Customize chart layout
    fig.update_layout(
        height=600,
        title_x=0.5,
        xaxis_tickangle=-45,
        legend_title_text='球员 / Player'
    )
    st.plotly_chart(fig, use_container_width=True)

# --- 7. 详细数据表格 / Detailed Data Table ---
st.markdown("### 📜 详细数据表 / Detailed Data Table")
with st.expander("点击查看所选球员在当前筛选范围内的详细赛季数据 / Click to see detailed seasonal data for selected players within the current filters"):
    display_cols = ['Player', 'Season', 'Age', 'Squad', 'League', 'MP', 'Min', 'Gls', 'Ast', 'xG', 'xA', 'Sh/90', 'SCA90']
    existing_display_cols = [col for col in display_cols if col in player_df.columns]
    
    st.dataframe(
        player_df[existing_display_cols].sort_values(by=['Player', 'Season'], ascending=[True, False]),
        use_container_width=True
    )
