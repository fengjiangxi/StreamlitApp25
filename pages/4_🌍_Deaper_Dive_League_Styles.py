import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from utils import get_iso_alpha_mapping, add_global_filters  # <-- 新增导入 / NEW: Import functions

# --- 1. 页面配置 / Page Configuration ---
st.set_page_config(page_title="联赛与国家风格 / League & National Styles", page_icon="🌍", layout="wide")

# --- 2. 调用全局侧边栏 / Call Global Sidebar ---
add_global_filters()  # <-- 新增调用 / NEW: Call function

# --- 3. 页面标题和介绍 / Page Title and Introduction ---
st.title("🌍 深度挖掘：联赛风格与世界人才分布 / Deeper Dive: League Styles & Global Talent Distribution")
st.markdown("这一章我们从两个宏观角度深入分析：不同联赛的战术风格差异，以及全球足球人才的地理分布。 / In this chapter, we take a deep dive from two macro perspectives: the tactical style differences between leagues, and the geographical distribution of global football talent.")

# --- 4. 数据加载和检查 / Data Loading and Check ---
if 'filtered_df' not in st.session_state or st.session_state.filtered_df.empty:
    st.warning("⚠️ 请调整侧边栏筛选器以生成数据。当前筛选条件下无可用数据。 / ⚠️ Please adjust the sidebar filters to generate data. No data available for the current selection.")
    st.stop()
filtered_df = st.session_state.filtered_df

# --- 5. 创建标签页 / Create Tabs ---
tab1, tab2 = st.tabs(["📊 联赛战术风格分析 / League Tactical Style Analysis", "🗺️ 世界人才分布图 / World Talent Distribution Map"])

# --- 6. 第一个标签页：联赛风格分析 / Tab 1: League Style Analysis ---
with tab1:
    st.header("联赛战术DNA：风格热力图与雷达画像 / League Tactical DNA: Style Heatmap & Radar Profiles")
    st.markdown("""
    传统的归一化雷达图可能会掩盖真实的数据差距。我们采用一种更科学的方法：
    Traditional normalized radar charts can obscure real data gaps. We adopt a more scientific approach:

    1.  **风格热力图 / Style Heatmap**: 下方的热力图展示了各个联赛在关键战术维度的**相对排名**（颜色深浅）和**真实数据**（图中数字）。您可以快速横向对比，发现各联赛的鲜明特点。/ The heatmap below shows each league's **relative ranking** (color intensity) and **actual data** (numbers in cells) across key tactical dimensions. You can quickly compare leagues horizontally to discover their distinct characteristics.
    2.  **独立雷达画像 / Individual Radar Profiles**: 在热力图下方选择您感兴趣的联赛，系统将为它们生成独立的、基于真实数值的雷达图，让您深入观察每个联赛的“战术形状”。/ Below the heatmap, select the leagues you are interested in. The system will generate individual radar charts based on their actual values, allowing you to closely examine the "tactical shape" of each league.
    """)

    style_metrics_def = {
        '场均渐进式传球 / Avg Progressive Passes p90': 'PrgP',
        '场均渐进式盘带 / Avg Progressive Carries p90': 'PrgC',
        '场均传中 / Avg Crosses p90': 'Crs',
        '场均铲抢+拦截 / Avg Tackles+Interceptions p90': ['Tkl', 'Int'],
        '场均犯规 / Avg Fouls p90': 'Fls',
    }

    required_cols = ['League', '90s', 'PrgP', 'PrgC', 'Crs', 'Tkl', 'Int', 'Fls']
    if not all(col in filtered_df.columns for col in required_cols):
        missing_cols = [col for col in required_cols if col not in filtered_df.columns]
        st.error(f"数据缺失，无法进行风格分析。需要以下列: {', '.join(required_cols)}。当前缺失: {', '.join(missing_cols)} / Data missing, cannot perform style analysis. The following columns are required: {', '.join(required_cols)}. Currently missing: {', '.join(missing_cols)}")
    else:
        # 辅助函数计算风格指标 / Helper function to calculate style metrics
        def calculate_style_metrics(df_group):
            total_90s = df_group['90s'].sum()
            if total_90s == 0:
                return pd.Series([0] * len(style_metrics_def), index=style_metrics_def.keys())

            metrics = {}
            metrics['场均渐进式传球 / Avg Progressive Passes p90'] = df_group['PrgP'].sum() / total_90s
            metrics['场均渐进式盘带 / Avg Progressive Carries p90'] = df_group['PrgC'].sum() / total_90s
            metrics['场均传中 / Avg Crosses p90'] = df_group['Crs'].sum() / total_90s
            metrics['场均铲抢+拦截 / Avg Tackles+Interceptions p90'] = (df_group['Tkl'].sum() + df_group['Int'].sum()) / total_90s
            metrics['场均犯规 / Avg Fouls p90'] = df_group['Fls'].sum() / total_90s
            
            return pd.Series(metrics)

        league_style_raw = filtered_df.groupby('League').apply(calculate_style_metrics)

        if league_style_raw.shape[0] < 2:
            st.info("需要至少两个联赛的数据才能进行比较。请在侧边栏选择更多联赛。 / At least two leagues are required for comparison. Please select more leagues in the sidebar.")
        else:
            # --- 6.1 风格热力图 / Style Heatmap ---
            st.subheader("风格热力图：宏观对比 / Style Heatmap: Macro Comparison")
            
            league_style_percentile = league_style_raw.rank(pct=True)

            fig_heatmap = go.Figure(data=go.Heatmap(
                z=league_style_percentile.values,
                x=league_style_percentile.columns,
                y=league_style_percentile.index,
                text=league_style_raw.values,
                texttemplate="%{text:.2f}",
                textfont={"size":11, "color":"white"},
                colorscale='Viridis',
                colorbar=dict(title='百分位排名 / Percentile Rank'),
                hoverongaps=False,
                hovertemplate='<b>联赛 / League:</b> %{y}<br><b>指标 / Metric:</b> %{x}<br><b>真实值 / Value:</b> %{text:.2f}<br><b>排名 / Rank:</b> %{z:.0%}<extra></extra>'
            ))
            fig_heatmap.update_layout(
                title='联赛战术风格热力图 (颜色=排名, 数字=真实值) / League Tactical Style Heatmap (Color=Rank, Number=Value)',
                xaxis_title='战术维度 / Tactical Dimension',
                yaxis_title='联赛 / League',
                height=max(400, 50 * league_style_raw.shape[0])
            )
            st.plotly_chart(fig_heatmap, use_container_width=True)

            # --- 6.2 独立雷达画像 / Individual Radar Profiles ---
            st.subheader("独立雷达画像：细节钻取 / Individual Radar Profiles: Detailed Drill-Down")
            selected_leagues = st.multiselect(
                "选择联赛以查看其详细战术画像: / Select leagues to view their detailed tactical profiles:",
                options=league_style_raw.index.tolist(),
                default=league_style_raw.index.tolist()[:1]
            )

            if selected_leagues:
                num_cols = min(len(selected_leagues), 3)
                cols = st.columns(num_cols)
                
                categories = league_style_raw.columns.tolist()
                
                for i, league in enumerate(selected_leagues):
                    with cols[i % num_cols]:
                        fig_radar = go.Figure()
                        r_values = league_style_raw.loc[league].values
                        
                        fig_radar.add_trace(go.Scatterpolar(
                            r=r_values,
                            theta=categories,
                            fill='toself',
                            name=league
                        ))
                        
                        fig_radar.update_layout(
                            title=f'<b>{league}</b><br>战术画像 (真实数值) / Tactical Profile (Actual Values)',
                            polar=dict(radialaxis=dict(visible=True)),
                            showlegend=False,
                            height=400,
                            margin=dict(l=40, r=40, t=60, b=40)
                        )
                        st.plotly_chart(fig_radar, use_container_width=True)
            else:
                st.info("请至少选择一个联赛以显示其雷达画像。 / Please select at least one league to display its radar profile.")

# --- 7. 第二个标签页：世界人才分布图 / Tab 2: World Talent Distribution Map ---
with tab2:
    st.header("世界球员人才分布 / Global Player Talent Distribution")
    st.markdown("这张地图展示了在您选择的赛季和联赛范围内，球员主要来自哪些国家。颜色越深，代表该国贡献的球员数量越多。 / This map shows the primary countries of origin for players within your selected seasons and leagues. Darker colors indicate a higher number of players from that country.")

    if not all(col in filtered_df.columns for col in ['Nation', 'PlayerID', 'Gls', 'Age']):
        st.error("数据缺失，无法生成人才分布图。需要 Nation, PlayerID, Gls, Age 列。 / Data missing, cannot generate talent map. Requires Nation, PlayerID, Gls, Age columns.")
    else:
        df_for_map = filtered_df.copy()

        uk_nations_map = {
            'ENG': 'United Kingdom',
            'SCO': 'United Kingdom',
            'WAL': 'United Kingdom',
            'NIR': 'United Kingdom'
        }
        
        df_for_map['Nation'] = df_for_map['Nation'].replace(uk_nations_map)
        
        nation_stats = df_for_map.groupby('Nation').agg(
            Player_Count=('PlayerID', 'nunique'),
            Total_Goals=('Gls', 'sum'),
            Average_Age=('Age', 'mean')
        ).reset_index().sort_values('Player_Count', ascending=False)

        iso_map = get_iso_alpha_mapping()
        if 'United Kingdom' not in iso_map:
            iso_map['United Kingdom'] = 'GBR'
            
        nation_stats['iso_alpha'] = nation_stats['Nation'].map(iso_map)
        
        nation_stats_mapped = nation_stats.dropna(subset=['iso_alpha'])

        if nation_stats_mapped.empty:
            st.info("无法生成地图，可能是因为筛选出的球员国籍不在我们的地图代码库中。 / Cannot generate map. This may be because the nationalities of the filtered players are not in our map code database.")
        else:
            fig_map = px.choropleth(
                nation_stats_mapped,
                locations="iso_alpha",
                color="Player_Count",
                hover_name="Nation",
                hover_data={ 'iso_alpha': False, 'Player_Count': True, 'Total_Goals': True, 'Average_Age': ':.1f' },
                color_continuous_scale=px.colors.sequential.YlOrRd,
                title="各国家球员数量分布 / Player Count Distribution by Country",
                labels={ 
                    'Player_Count': '球员数量 / Player Count', 
                    'Total_Goals': '总进球数 / Total Goals', 
                    'Average_Age': '平均年龄 / Average Age' 
                }
            )
            fig_map.update_layout(margin={"r":0,"t":40,"l":0,"b":0})
            st.plotly_chart(fig_map, use_container_width=True)

            st.markdown("#### 球员来源国 Top 10 / Top 10 Player Origin Countries")
            st.dataframe(
                nation_stats[['Nation', 'Player_Count', 'Total_Goals', 'Average_Age']].head(10).style.format({
                    'Average_Age': '{:.1f}'
                }),
                use_container_width=True
            )
