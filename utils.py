import streamlit as st
import pandas as pd
import numpy as np

# 使用Streamlit的缓存功能，避免重复加载和处理数据
# Use Streamlit's caching to avoid reloading and reprocessing data on each run
@st.cache_data
def load_and_clean_data(past_path, present_path):
    """
    加载、合并、清洗数据并进行特征工程。
    这是整个应用的数据基础。
    ---
    Loads, merges, cleans data, and performs feature engineering.
    This is the data foundation for the entire application.
    """
    try:
        df_past = pd.read_csv(past_path)
        df_present = pd.read_csv(present_path)
    except FileNotFoundError:
        st.error("数据文件未找到，请确保 All_Players_1992-2025.csv 和 Season_2025-2026.csv 在项目根目录中。 / Data files not found. Please ensure All_Players_1992-2025.csv and Season_2025-2026.csv are in the project's root directory.")
        return pd.DataFrame(), pd.DataFrame() # 返回空DataFrame以避免崩溃 / Return empty DataFrames to avoid crashing
    except Exception as e:
        st.error(f"读取数据文件时发生错误 / Error reading data files: {str(e)}")
        return pd.DataFrame(), pd.DataFrame()
    
    # 1. 合并数据集 / Merge datasets
    df_combined = pd.concat([df_past, df_present], ignore_index=True)
    raw_df = df_combined.copy() # 保留一份原始副本用于数据质量报告 / Keep a raw copy for the data quality report

    # 2. 数据清洗 / Data Cleaning
    key_columns = ['Nation', 'Pos', 'Age']
    existing_key_columns = [col for col in key_columns if col in df_combined.columns]
    
    if existing_key_columns:
        rows_before = len(df_combined)
        df_cleaned = df_combined.dropna(subset=existing_key_columns)
        rows_after = len(df_cleaned)
        # st.write(f"因关键列 {existing_key_columns} 缺失而删除 {rows_before - rows_after} 行。 / Dropped {rows_before - rows_after} rows due to missing key columns {existing_key_columns}.")
    else:
        # st.warning("未找到关键列 ('Nation', 'Pos', 'Age')，将保留所有记录。/ Key columns ('Nation', 'Pos', 'Age') not found, keeping all records.")
        df_cleaned = df_combined.copy()
    
    # 填充奖项列和数值列的缺失值 / Fill missing values in award columns and numeric columns
    award_columns = ['Ballon d or', 'European Golden Shoe', 'League Won', 'UCL_Won', 'The Best FIFA Mens Player', 'UEFA Best Player']
    existing_award_columns = [col for col in award_columns if col in df_cleaned.columns]
    
    if existing_award_columns:
        for col in existing_award_columns:
            if df_cleaned[col].isnull().sum() > 0:
                df_cleaned[col] = df_cleaned[col].fillna(0)
    
    # 填充数值列的缺失值 / Fill missing values in numeric columns
    numeric_columns = df_cleaned.select_dtypes(include=np.number).columns.tolist()
    for col in numeric_columns:
        if df_cleaned[col].isnull().sum() > 0:
            if col in ['Gls', 'Ast', 'Min']:
                df_cleaned[col] = df_cleaned[col].fillna(0)
            else:
                median_val = df_cleaned[col].median()
                df_cleaned[col] = df_cleaned[col].fillna(median_val)

    # 4. 特征工程 / Feature Engineering
    
    # 创建 Era (时代) 列 / Create 'Era' column
    if 'Season' in df_cleaned.columns:
        def assign_era(season):
            try:
                start_year = int(str(season).split('-')[0])
                if 1992 <= start_year <= 1999: return '1990s'
                if 2000 <= start_year <= 2009: return '2000s'
                if 2010 <= start_year <= 2019: return '2010s'
                if 2020 <= start_year <= 2026: return '2020s'
                return 'Unknown'
            except:
                return 'Unknown'
        
        df_cleaned['Era'] = df_cleaned['Season'].astype(str).apply(assign_era)

    # 创建 Main Position (主要位置) 列 / Create 'Main Position' column
    position_column = 'Pos' if 'Pos' in df_cleaned.columns else 'Position' if 'Position' in df_cleaned.columns else None
    
    if position_column:
        df_cleaned['Main Position'] = df_cleaned[position_column].apply(lambda x: str(x).split(',')[0] if pd.notnull(x) else 'Unknown')
    else:
        df_cleaned['Main Position'] = 'Unknown'

    # 计算比率指标并处理除以零的问题 / Calculate ratio metrics and handle division by zero
    with np.errstate(divide='ignore', invalid='ignore'):
        if all(col in df_cleaned.columns for col in ['Gls', 'Ast', '90s']):
            df_cleaned['Goal Contribution per 90'] = ((df_cleaned['Gls'] + df_cleaned['Ast']) / df_cleaned['90s']).fillna(0)
            df_cleaned['Goal Contribution per 90'] = df_cleaned['Goal Contribution per 90'].replace([np.inf, -np.inf], 0)
        
        if all(col in df_cleaned.columns for col in ['SoT', 'Sh']):
            df_cleaned['SoT%'] = ((df_cleaned['SoT'] / df_cleaned['Sh']) * 100).fillna(0)
            df_cleaned['SoT%'] = df_cleaned['SoT%'].replace([np.inf, -np.inf], 0)
    
    df_cleaned.replace([np.inf, -np.inf], 0, inplace=True)
    
    # 添加球员ID（如果不存在）/ Add PlayerID if it doesn't exist
    if 'PlayerID' not in df_cleaned.columns and 'Player' in df_cleaned.columns:
        df_cleaned['PlayerID'] = df_cleaned['Player'].astype('category').cat.codes
    
    return df_cleaned, raw_df

def analyze_data_quality(df, raw_df):
    """
    分析数据质量并提供报告
    Analyzes data quality and provides a report
    """
    st.header("数据质量分析报告 / Data Quality Analysis Report")
    
    # 基本信息 / Basic Information
    st.subheader("数据集基本信息 / Dataset Basic Info")
    st.write(f"- 清洗后总行数 / Total Rows (Cleaned): {len(df):,}")
    st.write(f"- 总列数 / Total Columns: {len(df.columns)}")
    st.write(f"- 原始数据行数 / Raw Data Rows: {len(raw_df):,}")
    
    # 数据类型 / Data Types
    st.subheader("数据类型分布 / Data Type Distribution")
    dtypes_count = df.dtypes.value_counts()
    for dtype, count in dtypes_count.items():
        st.write(f"- {dtype}: {count} 列 / columns")
    
    # 缺失值分析 / Missing Value Analysis
    st.subheader("缺失值分析（清洗后）/ Missing Value Analysis (Post-Cleaning)")
    missing_data = df.isnull().sum()
    missing_data = missing_data[missing_data > 0].sort_values(ascending=False)
    if len(missing_data) > 0:
        st.write("存在缺失值的列 / Columns with missing values:")
        for col, count in missing_data.items():
            percentage = (count / len(df)) * 100
            st.write(f"- {col}: {count} ({percentage:.2f}%)")
    else:
        st.success("✅ 无缺失值 / No missing values found.")
    
    # 重复值分析 / Duplicate Value Analysis
    st.subheader("重复值分析 / Duplicate Value Analysis")
    duplicate_rows = df.duplicated().sum()
    if duplicate_rows > 0:
        st.warning(f"⚠️ 发现 {duplicate_rows} 行重复数据 / Found {duplicate_rows} duplicate rows ({(duplicate_rows/len(df)*100):.2f}%)")
    else:
        st.success("✅ 无重复行 / No duplicate rows found.")
    
    # 异常值分析（针对数值列）/ Outlier Analysis (for numeric columns)
    st.subheader("数值列统计摘要 / Numeric Columns Summary")
    numeric_columns = df.select_dtypes(include=np.number).columns.tolist()
    if len(numeric_columns) > 0:
        st.write(df[numeric_columns].describe())
        
        # 特别检查知名球员的数据 / Sanity check on famous players' data
        if 'Player' in df.columns:
            st.write("#### 知名球员数据抽查 / Famous Player Data Check:")
            famous_players = ['Cristiano Ronaldo', 'Lionel Messi']
            key_metrics = ['Gls', 'Ast', 'Min', 'xG', 'xA'] if 'xG' in df.columns else ['Gls', 'Ast', 'Min']
            
            for player in famous_players:
                player_data = df[df['Player'] == player]
                if not player_data.empty:
                    st.write(f"**{player}**:")
                    for metric in key_metrics:
                        if metric in player_data.columns:
                            mean_val = player_data[metric].mean()
                            max_val = player_data[metric].max()
                            st.write(f"  - {metric}: 平均(Avg) {mean_val:.2f}, 最大(Max) {max_val}")
    else:
        st.write("无数值列可供分析 / No numeric columns to analyze.")

def get_iso_alpha_mapping():
    """
    提供一个国家缩写到ISO Alpha-3代码的映射，用于地图可视化。
    这避免了安装额外的地理库。
    ---
    Provides a mapping from country abbreviations to ISO Alpha-3 codes for map visualization.
    This avoids installing additional geo libraries.
    """
    return {
        'ENG': 'GBR', 'ESP': 'ESP', 'ITA': 'ITA', 'GER': 'DEU', 'FRA': 'FRA', 'NED': 'NLD',
        'POR': 'PRT', 'ARG': 'ARG', 'BRA': 'BRA', 'BEL': 'BEL', 'URU': 'URY', 'COL': 'COL',
        'CRO': 'HRV', 'SUI': 'CHE', 'DEN': 'DNK', 'SWE': 'SWE', 'NOR': 'NOR', 'POL': 'POL',
        'SEN': 'SEN', 'NGA': 'NGA', 'CMR': 'CMR', 'GHA': 'GHA', 'CIV': 'CIV', 'MAR': 'MAR',
        'USA': 'USA', 'MEX': 'MEX', 'CAN': 'CAN', 'JPN': 'JPN', 'KOR': 'KOR', 'AUS': 'AUS',
        'SRB': 'SRB', 'TUR': 'TUR', 'GRE': 'GRC', 'CZE': 'CZE', 'SCO': 'GBR', 'IRL': 'IRL',
        'WAL': 'GBR', 'AUT': 'AUT', 'BIH': 'BIH'
        # 可以根据需要继续添加更多国家的映射 / More country mappings can be added as needed
    }
    
def add_global_filters():
    """
    在侧边栏创建全局筛选器，并过滤数据。
    这个函数应该在每个页面脚本的开头被调用。
    ---
    Creates global filters in the sidebar and filters the data.
    This function should be called at the beginning of each page script.
    """
    st.sidebar.header("🔍 全局筛选器 / Global Filters")

    # 检查数据是否已加载 / Check if data is loaded
    if 'df' not in st.session_state or st.session_state.df.empty:
        st.sidebar.error("数据未加载，请返回主页。/ Data not loaded. Please return to the main page.")
        st.error("数据未加载，请返回主页运行应用。/ Data not loaded. Please return to the main page and run the app.")
        st.stop() # 停止执行页面 / Stop page execution

    df_for_filters = st.session_state.df

    # 1. 赛季范围选择 / Season Range Selection
    seasons = sorted([s for s in df_for_filters['Season'].unique() if pd.notnull(s)])
    if seasons:
        selected_season_range = st.sidebar.select_slider(
            '选择赛季范围 / Select Season Range:',
            options=seasons,
            value=(seasons[0], seasons[-1])
        )
    else:
        selected_season_range = ("", "")

    # 2. 联赛选择 / League Selection
    leagues = sorted([l for l in df_for_filters['League'].unique() if pd.notnull(l)])
    selected_leagues = st.sidebar.multiselect(
        '选择联赛 / Select Leagues:',
        options=leagues,
        default=leagues
    )

    # 3. 球员位置选择 / Player Position Selection
    positions = sorted([p for p in df_for_filters['Main Position'].unique() if pd.notnull(p)])
    selected_positions = st.sidebar.multiselect(
        '选择球员位置 / Select Player Positions:',
        options=positions,
        default=positions
    )

    # 4. 最低上场时间筛选 / Minimum Minutes Played Filter
    max_minutes = int(df_for_filters['Min'].max()) if not pd.isna(df_for_filters['Min'].max()) else 10000
    min_minutes_played = st.sidebar.slider(
        '最低上场分钟数 / Minimum Minutes Played:',
        min_value=0,
        max_value=max_minutes,
        value=900,
        step=90
    )

    # --- 根据筛选器过滤DataFrame / Filter DataFrame based on selections ---
    base_df = st.session_state.df

    filtered_df = base_df[
        (base_df['Season'] >= selected_season_range[0]) & 
        (base_df['Season'] <= selected_season_range[1]) &
        (base_df['League'].isin(selected_leagues)) &
        (base_df['Main Position'].isin(selected_positions)) &
        (base_df['Min'] >= min_minutes_played)
    ]

    # 将过滤后的数据存入session_state，供所有页面使用
    # Store the filtered data in session_state for use across all pages
    st.session_state.filtered_df = filtered_df
