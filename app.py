import streamlit as st
import pandas as pd
# 导入新创建的函数 / Import newly created functions
from utils import load_and_clean_data, analyze_data_quality, add_global_filters

# --- 页面全局配置 / Page Global Configuration ---
st.set_page_config(
    page_title="现代足球演变分析 / Modern Football Evolution Analysis",
    page_icon="⚽",
    layout="wide"
)

# --- 数据加载 / Data Loading ---
# 仅在session_state中没有数据时才加载 / Load data only if it's not already in session_state
if 'df' not in st.session_state:
    with st.spinner("正在加载和分析数据... / Loading and analyzing data..."):
        df, raw_df = load_and_clean_data(
            'All_Players_1992-2025.csv', 
            'Season_2025-2026.csv'
        )
    if not df.empty:
        st.session_state.df = df
        st.session_state.raw_df = raw_df
    else:
        st.error("数据加载失败，请检查文件。 / Data loading failed, please check the files.")
        st.stop()

# --- Logo 图片展示 / Logo Image Display ---
# 在侧边栏顶部显示logo图片 / Display logo images at the top of the sidebar
with st.sidebar:
    st.image("image/efrei.png", width=150)  # 调整宽度以适应侧边栏 / Adjust width to fit the sidebar
    st.image("image/WUT-Logo.png", width=150)  # 调整宽度以适应侧边栏 / Adjust width to fit the sidebar
    st.markdown("**Course: Data Visualization 2025**")
    st.markdown("**Prof. Mano Mathew**")
    st.markdown("[Check out this LinkedIn](https://www.linkedin.com/in/manomathew/)", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("[GitHub 项目地址](https://github.com/fengjiangxi/StreamlitApp25)", unsafe_allow_html=True)

# --- 调用全局侧边栏函数 / Call Global Sidebar Function ---
# 这会创建侧边栏并更新 st.session_state.filtered_df / This creates the sidebar and updates st.session_state.filtered_df
add_global_filters()

st.markdown("---")

# --- 标题 / Title ---
st.title("现代足球演变分析仪表盘 / Modern Football Evolution Analysis Dashboard")
st.markdown("---")

# 从 session_state 中获取过滤后的数据 / Get filtered data from session_state
filtered_df = st.session_state.filtered_df

# --- 全局KPI指标栏 / Global KPI Metrics ---
st.markdown("## 筛选结果概览 / Filtered Results Overview (KPIs)")
if not filtered_df.empty:
    kpi_cols = st.columns(4)
    kpi_cols[0].metric(label="球员赛季记录数 / Player-Season Records", value=f"{len(filtered_df):,}")
    kpi_cols[1].metric(label="独立球员数量 / Unique Players", value=f"{filtered_df['PlayerID'].nunique():,}")
    kpi_cols[2].metric(label="总进球数 / Total Goals", value=f"{int(filtered_df['Gls'].sum()):,}")
    kpi_cols[3].metric(label="球员平均年龄 / Average Player Age", value=f"{filtered_df['Age'].mean():.1f} 岁 / years")
else:
    st.info("当前筛选条件下无数据。 / No data available for the current selection.")

st.markdown("---")

# --- 欢迎页面内容 / Welcome Page Content ---
st.markdown("## 项目简介 / Project Introduction")
st.markdown("""
本项目旨在通过对过去30年五大联赛的球员数据进行深入分析，揭示现代足球在**战术风格**、**比赛节奏**和**球员角色**等方面的演变。

This project aims to reveal the evolution of modern football in aspects such as **tactical styles**, **game pace**, and **player roles** by deeply analyzing player data from the top five leagues over the past 30 years.

### 如何使用 / How to Use
1.  **使用左侧的全局筛选器 / Use the global filters on the left** 
来定义您感兴趣的数据范围。上方的KPI指标栏和所有页面的分析都会实时反映您的筛选结果。 / to define the data range you are interested in. The KPI metrics above and the analysis on all pages will update in real-time to reflect your selections.
2.  **在左侧导航栏中选择不同的章节 / Select different chapters in the left navigation bar**
深入探索我们为您准备的数据故事。/ to dive deeper into the data stories we have prepared for you.

👇 请从左侧选择一个章节开始您的探索之旅！ / Please select a chapter from the left to begin your exploration!
""")

if not filtered_df.empty:
    st.info(f"当前仪表盘的所有分析均基于您筛选出的 **{len(filtered_df):,}** 条球员赛季记录。 / All analyses on this dashboard are based on the **{len(filtered_df):,}** player-season records you have filtered.")