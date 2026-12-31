import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import warnings
import streamlit as st

warnings.filterwarnings('ignore')

# -------------------------- 全局配置 --------------------------
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 电影主题颜色方案 - 优化版
MOVIE_THEME = {
    "深蓝": "#1C2B4A",      # 夜晚天空色
    "影院蓝": "#2C3E50",     # 影院深蓝
    "幕布红": "#8B0000",      # 电影幕布红
    "金色": "#D4AF37",      # 金像奖金色
    "胶片紫": "#6A5ACD",     # 胶片紫色
    "柔和米": "#F5F5DC",     # 柔和背景
    "银幕白": "#F8F8FF",     # 银幕白色
    "高亮青": "#00CED1",     # 高亮色
    "清洗前": "#D4C237",
    "清洗后": "#6A5ACD",
    "卡片蓝": "#4A6FA5"      # 卡片蓝色
}

# 年代划分
DECADE_MAP = {
    "1940之前": (1895, 1939),
    "1940-1949": (1940, 1949),
    "1950-1959": (1950, 1959),
    "1960-1969": (1960, 1969),
    "1970-1979": (1970, 1979),
    "1980-1989": (1980, 1989),
    "1990-1999": (1990, 1999),
    "2000-2009": (2000, 2009),
    "2010-2019": (2010, 2019)
}
ALL_DECADE_OPTION = "1940-2019"

# 预设主流类型（无"其他"）
MAIN_GENRES = [
    "剧情", "喜剧", "动作", "爱情", "科幻", 
    "悬疑", "犯罪", "动画", "战争", "纪录片", 
    "惊悚", "冒险", "家庭", "武侠", "奇幻"
]
GENRE_COLORS = {
    "剧情": "#1C2B4A",    # 深蓝
    "喜剧": "#D4AF37",    # 金色
    "动作": "#8B0000",    # 暗红
    "爱情": "#E75480",    # 玫瑰红
    "科幻": "#00CED1",    # 青色
    "悬疑": "#6A5ACD",    # 影院紫
    "犯罪": "#2C3E50",    # 胶片灰
    "动画": "#FF6B6B",    # 珊瑚红
    "战争": "#8B4513",    # 棕色
    "纪录片": "#4682B4",  # 钢蓝
    "惊悚": "#800080",    # 紫色
    "冒险": "#228B22",    # 森林绿
    "家庭": "#FFA500",    # 橙色
    "武侠": "#DC143C",    # 深红
    "奇幻": "#9370DB"     # 中紫
}

# 数据标准化别名（确保一致性）
GENRE_ALIAS = {"动作片": "动作", "喜剧片": "喜剧", "爱情片": "爱情", "科幻片": "科幻", 
               "悬疑片": "悬疑", "犯罪片": "犯罪", "动画片": "动画", "战争片": "战争"}
COUNTRY_ALIAS = {
    "中国大陆": "中国", "中国内地": "中国", "香港": "中国香港", "台湾": "中国台湾",
    "USA": "美国", "U.S.A.": "美国", "英国UK": "英国", "日本JPN": "日本",
    "南韩": "韩国", "Korea": "韩国", "德意志": "德国", "法兰西": "法国"
}
CORE_ROLES = ["actor", "director", "author"]

# -------------------------- 会话状态初始化 --------------------------
def init_session_state():
    """初始化会话状态"""
    if 'cleaning_done' not in st.session_state:
        st.session_state.cleaning_done = False
    if 'clean_result' not in st.session_state:
        st.session_state.clean_result = None
    if 'dataset_option' not in st.session_state:
        st.session_state.dataset_option = "电影数据"
    if 'selected_decade' not in st.session_state:
        st.session_state.selected_decade = ALL_DECADE_OPTION

# -------------------------- 侧边栏设计 --------------------------
def sidebar_menu():
    """侧边栏菜单设计"""
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2991/2991112.png", width=60)
    
    st.sidebar.markdown("""
    <div style="text-align: center; margin-bottom: 30px; padding: 15px; background: linear-gradient(135deg, #1C2B4A, #2C3E50); border-radius: 10px;">
        <h2 style="color: #D4AF37; font-family: 'Arial Black', sans-serif; margin: 10px 0;">🎬 CineData Studio</h2>
        <p style="color: #F5F5DC; font-size: 0.9em; font-weight: bold; margin: 5px 0;">大数据下的 “冷门神作”画像与创作密码</p>
        <div style="height: 2px; background: linear-gradient(90deg, #D4AF37, #6A5ACD); margin: 10px 0;"></div>
    </div>
    """, unsafe_allow_html=True)
    
    # 页面选择 - 使用新的模块名称
    st.sidebar.markdown("### 📋 导航菜单")
    page = st.sidebar.radio(
        "选择功能模块",
        ["🎭 数据清洗中心", "📊 电影聚类", "🔍 影人关联网", "☁️ 词云 & 关联规则", "📈 电影相似推荐"],
        index=0
    )
    
    # # 装饰性元素
    # st.sidebar.markdown("---")
    # st.sidebar.markdown("""
    # <div style="text-align: center; padding: 15px; background: rgba(255,255,255,0.1); border-radius: 8px;">
    #     <p style="color: #D4AF37; font-size: 0.9em; margin: 5px 0;">✨ 数据质量是分析的基石</p>
    #     <p style="color: #F5F5DC; font-size: 0.9em; margin: 5px 0;">🎥 用数据讲述电影故事</p>
    # </div>
    # """, unsafe_allow_html=True)
    
    return page

# -------------------------- 数据加载（整合三个数据集） --------------------------
@st.cache_data(ttl=3600)
def load_raw_data():
    """加载三个原始数据集，处理编码和文件缺失异常"""
    # 通用安全读取函数
    def safe_read_csv(file_path):
        try:
            return pd.read_csv(file_path, encoding="utf-8")
        except UnicodeDecodeError:
            return pd.read_csv(file_path, encoding="gbk")
        except FileNotFoundError:
            st.warning(f"⚠️ 未找到{file_path}，生成测试数据运行...")
            return pd.DataFrame()
    
    # 1. 加载电影数据
    movie_df = safe_read_csv("data/movies.csv")
    
    # 2. 加载影人数据
    person_df = safe_read_csv("data/person.csv")
    
    # 3. 加载关系数据
    rel_df = safe_read_csv("data/relationships.csv")
    
    return movie_df, person_df, rel_df


# -------------------------- 数据清洗（整合三个数据集） --------------------------
@st.cache_data(ttl=3600)
def clean_all_data(movie_raw, person_raw, rel_raw):
    """清洗三个数据集，确保数据质量和关联性"""
    # ============== 1. 电影数据清洗 ==============
    movie_df = movie_raw.copy()
    
    # 1.1 缺失值统计（保留所有字段）
    movie_missing_stats = {
        "字段名": movie_df.columns,
        "缺失值数量": movie_df.isnull().sum().values,
        "缺失值占比(%)": (movie_df.isnull().sum() / len(movie_df) * 100).round(2).values
    }
    movie_missing_df = pd.DataFrame(movie_missing_stats)

    # 1.2 基础清洗（移除了年份过滤和类型过滤）
    movie_df["year"] = pd.to_numeric(movie_df["year"], errors="coerce")
    # 注释掉年份过滤
    # movie_df = movie_df[(movie_df["year"] >= 1900) & (movie_df["year"] <= 2019)]  # 年份过滤
    
    movie_df["genre"] = movie_df["genre"].fillna("").astype(str).str.replace(" ", "").replace(GENRE_ALIAS)
    movie_df["country"] = movie_df["country"].fillna("未知").astype(str).str.replace(" ", "").replace(COUNTRY_ALIAS)
    movie_df["summary"] = movie_df["summary"].fillna("无简介")
    movie_df["tags"] = movie_df["tags"].fillna("无标签")
    
    # 记录rating填充前的数据
    rating_missing_before = movie_df["rating"].isnull().sum()
    movies_with_missing_rating = movie_df[movie_df["rating"].isnull()].copy()
    
    movie_df["rating"] = pd.to_numeric(movie_df["rating"], errors="coerce").fillna(movie_df["rating"].mean())
    rating_missing_after = movie_df["rating"].isnull().sum()
    
    movie_df["ratingsum"] = pd.to_numeric(movie_df["ratingsum"], errors="coerce").clip(lower=10)  # 评价人数最低10
    
    # 记录去重前的数据
    duplicates_before = movie_df.duplicated(subset=["name", "year"], keep=False).sum()
    duplicate_movies = movie_df[movie_df.duplicated(subset=["name", "year"], keep=False)].copy()
    
    movie_df = movie_df.drop_duplicates(subset=["name", "year"], keep="first")  # 去重（保留第一个）
    duplicates_after = movie_df.duplicated(subset=["name", "year"], keep=False).sum()

    # 1.3 年代划分
    def assign_decade(year):
        if pd.isna(year):
            return ""
        for decade, (s, e) in DECADE_MAP.items():
            if s <= year <= e:
                return decade
        if year < 1895:
            return "1940之前"
        elif year > 2019:
            return "2010-2019"
        return ""
    movie_df["decade"] = movie_df["year"].apply(assign_decade)

    # 1.4 拆分类型（不进行类型过滤）
    movie_df["genre_list"] = movie_df["genre"].apply(lambda x: x.split("/") if "/" in x else [x])
    # 注释掉类型过滤
    # movie_df["genre_list"] = movie_df["genre_list"].apply(lambda x: [g for g in x if g in MAIN_GENRES])
    # movie_df = movie_df[movie_df["genre_list"].apply(len) > 0]  # 移除无有效类型的电影

    # 1.5 预计算各年代类型数据
    decade_genre_data = {}
    for decade in DECADE_MAP.keys():
        decade_df = movie_df[movie_df["decade"] == decade]
        if decade_df.empty:
            decade_genre_data[decade] = pd.DataFrame({"类型": [], "数量": [], "占比(%)": []})
            continue
        # 展开所有类型，包括非主流类型
        genre_exploded = decade_df.explode("genre_list")
        genre_count = genre_exploded["genre_list"].value_counts().reset_index()
        genre_count.columns = ["类型", "数量"]
        genre_count["占比(%)"] = (genre_count["数量"] / genre_count["数量"].sum() * 100).round(2)
        decade_genre_data[decade] = genre_count
    # 全年代数据
    all_df = movie_df.copy()
    genre_exploded_all = all_df.explode("genre_list")
    genre_count_all = genre_exploded_all["genre_list"].value_counts().reset_index()
    genre_count_all.columns = ["类型", "数量"]
    genre_count_all["占比(%)"] = (genre_count_all["数量"] / genre_count_all["数量"].sum() * 100).round(2)
    decade_genre_data[ALL_DECADE_OPTION] = genre_count_all

    # 1.6 记录电影数据清洗详情
    movie_cleaning_details = {
        "rating填充详情": {
            "缺失数量": rating_missing_before,
            "受影响的电影": movies_with_missing_rating[["id", "name", "year"]].head(20).to_dict('records') if not movies_with_missing_rating.empty else []
        },
        "去重操作详情": {
            "去重前重复记录数": duplicates_before,
            "去重后重复记录数": duplicates_after,
            "移除的重复电影": duplicate_movies[["id", "name", "year", "genre"]].head(20).to_dict('records') if not duplicate_movies.empty else []
        }
    }

    # ============== 2. 影人数据清洗 ==============
    person_df = person_raw.copy()

    # 2.1 缺失值统计（统一字段名）
    person_missing_stats = {
        "字段名": person_df.columns,
        "缺失值数量": person_df.isnull().sum().values,
        "缺失值占比(%)": (person_df.isnull().sum() / len(person_df) * 100).round(2).values
    }
    person_missing_df = pd.DataFrame(person_missing_stats)

    # 记录清洗前的数量
    person_count_before = len(person_df)

    # 记录所有被移除的影人（不仅仅是缺失ID/姓名的）
    removed_persons_log = []

    # 2.2 基础清洗
    # 记录缺失ID/姓名的影人
    missing_id_or_name = person_df[person_df["id"].isnull() | person_df["name"].isnull()].copy()
    if not missing_id_or_name.empty:
        removed_persons_log.append({
            "类型": "缺失ID或姓名",
            "数量": len(missing_id_or_name),
            "记录": missing_id_or_name.head(10).to_dict('records')
        })

    # 移除无ID/姓名的影人
    person_df = person_df.dropna(subset=["id", "name"])

    # 记录去重前的ID数量
    ids_before_dedup = person_df["id"].nunique()

    # 按ID去重
    person_df_before_dedup = person_df.copy()
    person_df = person_df.drop_duplicates(subset=["id"], keep="first")

    # 记录被去重的记录
    if len(person_df_before_dedup) > len(person_df):
        duplicates_count = len(person_df_before_dedup) - len(person_df)
        duplicate_examples = person_df_before_dedup[person_df_before_dedup.duplicated(subset=["id"], keep=False)]
        if not duplicate_examples.empty:
            sample_duplicates = duplicate_examples[["id", "name"]].head(10).to_dict('records')
            removed_persons_log.append({
                "类型": "ID重复记录",
                "数量": duplicates_count,
                "记录": sample_duplicates
            })

    # 其他清洗步骤...
    person_df["sex"] = person_df["sex"].fillna("未知")
    person_df["birthday"] = pd.to_datetime(person_df["birthday"], errors="coerce")
    person_df["birthplace"] = person_df["birthplace"].fillna("未知").astype(str).str.replace(" ", "").replace(COUNTRY_ALIAS)
    person_df["summary"] = person_df["summary"].fillna("无简介")
    person_df.rename(columns={"id": "person_id"}, inplace=True)

    # 记录清洗后的数量
    person_count_after = len(person_df)

    # 记录影人清洗详情
    person_cleaning_details = {
        "清洗前记录数": person_count_before,
        "清洗后记录数": person_count_after,
        "移除记录总数": person_count_before - person_count_after,
        "移除详情": removed_persons_log
    }

    # ============== 3. 关系数据清洗 ==============
    rel_df = rel_raw.copy()
    
    # 3.1 缺失值统计（统一字段名）
    rel_missing_stats = {
        "字段名": rel_df.columns,
        "缺失值数量": rel_df.isnull().sum().values,
        "缺失值占比(%)": (rel_df.isnull().sum() / len(rel_df) * 100).round(2).values
    }
    rel_missing_df = pd.DataFrame(rel_missing_stats)

    # 3.2 基础清洗（保留所有角色）
    rel_df = rel_df.dropna(subset=["movie_id", "person_id", "role"])  # 移除关键字段缺失的记录
    # 注释掉核心角色过滤，保留所有角色
    # rel_df = rel_df[rel_df["role"].isin(CORE_ROLES)]  # 保留核心角色
    
    # 记录角色分布
    role_distribution = rel_df["role"].value_counts().reset_index()
    role_distribution.columns = ["角色", "数量"]
    role_distribution["占比(%)"] = (role_distribution["数量"] / role_distribution["数量"].sum() * 100).round(2)
    
    rel_df["movie_id"] = pd.to_numeric(rel_df["movie_id"], errors="coerce")
    rel_df["person_id"] = pd.to_numeric(rel_df["person_id"], errors="coerce")
    rel_df = rel_df.drop_duplicates()  # 去重

    # 3.3 关联有效性校验（仅保留电影/影人表中存在的记录）
    valid_movie_ids = movie_df["id"].unique()
    valid_person_ids = person_df["person_id"].unique()
    invalid_movie_rels = rel_df[~rel_df["movie_id"].isin(valid_movie_ids)]
    invalid_person_rels = rel_df[~rel_df["person_id"].isin(valid_person_ids)]
    
    rel_df = rel_df[rel_df["movie_id"].isin(valid_movie_ids)]
    rel_df = rel_df[rel_df["person_id"].isin(valid_person_ids)]

    # 3.4 合并影人姓名（便于后续使用）
    rel_df = pd.merge(rel_df, person_df[["person_id", "name"]], on="person_id", how="left")
    rel_df.rename(columns={"name": "person_name"}, inplace=True)

    # 记录关系数据清洗详情
    relationship_cleaning_details = {
        "角色分布": role_distribution.to_dict('records'),
        "无效电影关联": invalid_movie_rels.head(10).to_dict('records') if not invalid_movie_rels.empty else [],
        "无效影人关联": invalid_person_rels.head(10).to_dict('records') if not invalid_person_rels.empty else []
    }

    # ============== 4. 整合清洗结果（用于可视化） ==============
    clean_stats = {
        "数据集": ["电影数据", "影人数据", "关系数据"],
        "清洗前数量": [len(movie_raw), len(person_raw), len(rel_raw)],
        "清洗后数量": [len(movie_df), len(person_df), len(rel_df)],
        "保留率(%)": [
            round(len(movie_df)/len(movie_raw)*100, 2) if len(movie_raw) > 0 else 0,
            round(len(person_df)/len(person_raw)*100, 2) if len(person_raw) > 0 else 0,
            round(len(rel_df)/len(rel_raw)*100, 2) if len(rel_raw) > 0 else 0
        ]
    }
    clean_stats_df = pd.DataFrame(clean_stats)

    return {
        "movie": {"clean": movie_df, "missing": movie_missing_df, "raw": movie_raw},
        "person": {"clean": person_df, "missing": person_missing_df, "raw": person_raw},
        "relationship": {"clean": rel_df, "missing": rel_missing_df, "raw": rel_raw},
        "decade_genre_data": decade_genre_data,
        "clean_stats_df": clean_stats_df,
        "cleaning_details": {
            "movie": movie_cleaning_details,
            "person": person_cleaning_details,
            "relationship": relationship_cleaning_details
        }
    }

# -------------------------- 清洗详情展示 --------------------------
def show_cleaning_details(clean_result):
    """展示详细的清洗过程"""
    cleaning_details = clean_result["cleaning_details"]
    
    # 装饰性标题 - 使用紫色渐变设计
    st.markdown(f"""
    <div style="background: linear-gradient(90deg, {MOVIE_THEME['深蓝']}, {MOVIE_THEME['胶片紫']}); padding: 15px; border-radius: 10px; margin: 20px 0; border-left: 5px solid {MOVIE_THEME['金色']};">
        <h3 style="color: white; margin: 0; text-align: center; font-family: 'Georgia', serif;">🔍 详细清洗过程分析</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # 1. 电影数据清洗详情
    with st.expander("🎬 电影数据清洗详情", expanded=True):
        movie_details = cleaning_details["movie"]
        
        col1, col2 = st.columns(2)
        
        with col1:
            # 卡片式设计 - 使用紫色渐变框
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #F8F8FF, #F5F5DC); padding: 15px; border-radius: 10px; margin-bottom: 20px; border: 2px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <h4 style="color: {MOVIE_THEME['深蓝']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 8px;">📝 Rating填充操作</h4>
            """, unsafe_allow_html=True)
            
            rating_details = movie_details["rating填充详情"]
            
            if rating_details['缺失数量'] > 0:
                st.write(f"- rating缺失数量: {rating_details['缺失数量']}")
                if rating_details['受影响的电影']:
                    st.write("**受影响的电影:**")
                    affected_df = pd.DataFrame(rating_details['受影响的电影'])
                    st.dataframe(affected_df, width='stretch')
            else:
                st.success("✅ rating缺失数量: 0，无需填充")
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #F8F8FF, #F5F5DC); padding: 15px; border-radius: 10px; margin-bottom: 20px; border: 2px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <h4 style="color: {MOVIE_THEME['幕布红']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 8px;">🔗 去重操作</h4>
            """, unsafe_allow_html=True)
            
            dedup_details = movie_details["去重操作详情"]
            
            if dedup_details['去重前重复记录数'] > 0:
                st.write(f"- 发现重复记录: {dedup_details['去重前重复记录数']} 条")
                
                if dedup_details['移除的重复电影']:
                    st.write("**移除的重复电影（保留第一个）:**")
                    removed_df = pd.DataFrame(dedup_details['移除的重复电影'])
                    st.dataframe(removed_df, width='stretch')
            else:
                st.success("✅ 没有重复的电影记录")
            
            st.markdown("</div>", unsafe_allow_html=True)
    
    # 2. 影人数据清洗详情
    with st.expander("👤 影人数据清洗详情"):
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #F8F8FF, #F5F5DC); padding: 15px; border-radius: 10px; margin-bottom: 20px; border: 2px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            <h4 style="color: {MOVIE_THEME['金色']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['深蓝']}; padding-bottom: 8px;">🎭 影人数据清洗</h4>
        </div>
        """, unsafe_allow_html=True)
        
        person_details = cleaning_details["person"]
        
        # 显示清洗统计
        st.write(f"**清洗统计:**")
        st.write(f"- 清洗前: {person_details['清洗前记录数']:,} 条记录")
        st.write(f"- 清洗后: {person_details['清洗后记录数']:,} 条记录")
        st.write(f"- 移除总数: {person_details['移除记录总数']:,} 条记录")
        
        # 显示移除详情
        if person_details['移除详情']:
            st.write("**移除详情:**")
            for removal in person_details['移除详情']:
                st.write(f"- {removal['类型']}: {removal['数量']} 条")
                if removal['记录']:
                    with st.expander(f"查看{removal['类型']}示例"):
                        removed_df = pd.DataFrame(removal['记录'])
                        st.dataframe(removed_df, width='stretch')
        else:
            st.success("✅ 没有移除任何影人记录")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # 3. 关系数据清洗详情
    with st.expander("🔗 关系数据清洗详情"):
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #F8F8FF, #F5F5DC); padding: 15px; border-radius: 10px; margin-bottom: 20px; border: 2px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            <h4 style="color: {MOVIE_THEME['胶片紫']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 8px;">🎭 关系数据清洗</h4>
        """, unsafe_allow_html=True)
        
        rel_details = cleaning_details["relationship"]
        
        # 角色分布
        st.write("**角色分布统计:**")
        role_df = pd.DataFrame(rel_details["角色分布"])
        fig_role = px.pie(
            role_df, 
            values='数量', 
            names='角色',
            title='关系数据角色分布',
            color_discrete_sequence=[MOVIE_THEME["深蓝"], MOVIE_THEME["幕布红"], MOVIE_THEME["金色"], 
                                    MOVIE_THEME["胶片紫"], MOVIE_THEME["高亮青"], "#9370DB", "#4682B4"]
        )
        fig_role.update_layout(
            height=400,
            paper_bgcolor='white',
            plot_bgcolor='white',
            font=dict(color=MOVIE_THEME["深蓝"]),
            title_font=dict(size=18, color=MOVIE_THEME["深蓝"])
        )
        st.plotly_chart(fig_role, width='stretch')
        
        # 无效关联
        col1, col2 = st.columns(2)
        with col1:
            invalid_movie = rel_details["无效电影关联"]
            if invalid_movie:
                st.warning("**部分无效电影关联（电影ID在电影表中不存在）:**")
                st.write("这些关系记录引用了不存在的电影ID，可能是数据错误或电影已被删除。")
                invalid_movie_df = pd.DataFrame(invalid_movie)
                st.dataframe(invalid_movie_df, width='stretch')
            else:
                st.success("✅ 没有无效的电影关联")
        
        with col2:
            invalid_person = rel_details["无效影人关联"]
            if invalid_person:
                st.warning("**部分无效影人关联（影人ID在影人表中不存在）:**")
                st.write("这些关系记录引用了不存在的影人ID，可能是数据错误或影人已被删除。")
                invalid_person_df = pd.DataFrame(invalid_person)
                st.dataframe(invalid_person_df, width='stretch')
            else:
                st.success("✅ 没有无效的影人关联")
        
        st.markdown("</div>", unsafe_allow_html=True)

# -------------------------- 缺失值展示 --------------------------
def show_missing_data(missing_df):
    # 紫色渐变标题框
    st.markdown(f"""
    <div style="background: linear-gradient(90deg, {MOVIE_THEME['深蓝']}, {MOVIE_THEME['胶片紫']}); padding: 15px; border-radius: 10px; margin: 20px 0; border-left: 5px solid {MOVIE_THEME['金色']};">
        <h3 style="color: white; margin: 0; text-align: center; font-family: 'Georgia', serif;">📊 原始数据缺失情况统计</h3>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    with col1:
        fig = px.bar(
            missing_df,
            x="字段名",
            y="缺失值数量",
            color="缺失值占比(%)",
            color_continuous_scale=[[0, MOVIE_THEME["高亮青"]], [1, MOVIE_THEME["胶片紫"]]],
            title="各字段缺失值数量统计",
            labels={"缺失值数量": "缺失值个数", "字段名": "数据字段"},
            hover_data={"缺失值占比(%)": ":,.2f"},
            template="plotly_white"
        )
        fig.update_layout(
            height=400,
            paper_bgcolor='white',
            plot_bgcolor='white',
            font=dict(color=MOVIE_THEME["深蓝"]),
            title_font=dict(size=18, color=MOVIE_THEME["深蓝"]),
            xaxis=dict(tickangle=-45)
        )
        st.plotly_chart(fig, width='stretch')
    with col2:
        # 紫色渐变框
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #F8F8FF, #F5F5DC); padding: 15px; border-radius: 10px; margin-bottom: 20px; border: 2px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            <h4 style="color: {MOVIE_THEME['深蓝']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 8px;">数据明细</h4>
        """, unsafe_allow_html=True)
        
        st.dataframe(
            missing_df,
            width='stretch',
            column_config={
                "缺失值占比(%)": st.column_config.NumberColumn(format="%.2f%%")
            }
        )
        st.markdown("</div>", unsafe_allow_html=True)

# -------------------------- 清洗结果展示 --------------------------
def show_clean_summary(clean_stats_df):
    """展示清洗结果总结"""
    # 装饰性标题 - 紫色渐变
    st.markdown(f"""
    <div style="background: linear-gradient(90deg, {MOVIE_THEME['深蓝']}, {MOVIE_THEME['胶片紫']}); padding: 15px; border-radius: 10px; margin: 20px 0; border-left: 5px solid {MOVIE_THEME['金色']};">
        <h3 style="color: white; margin: 0; text-align: center; font-family: 'Georgia', serif;">✅ 数据清洗结果对比</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # 1. 清洗前后数量对比柱状图
    fig_compare = go.Figure()
    # 清洗前数据
    fig_compare.add_trace(go.Bar(
        x=clean_stats_df["数据集"],
        y=clean_stats_df["清洗前数量"],
        name="清洗前",
        marker_color=MOVIE_THEME["清洗前"],
        text=clean_stats_df["清洗前数量"].apply(lambda x: f"{x:,}"),
        textposition="auto"
    ))
    # 清洗后数据
    fig_compare.add_trace(go.Bar(
        x=clean_stats_df["数据集"],
        y=clean_stats_df["清洗后数量"],
        name="清洗后",
        marker_color=MOVIE_THEME["清洗后"],
        text=clean_stats_df["清洗后数量"].apply(lambda x: f"{x:,}"),
        textposition="auto"
    ))
    fig_compare.update_layout(
        title="三大数据集清洗前后数量对比",
        xaxis_title="数据集",
        yaxis_title="记录数量",
        barmode="group",
        height=400,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(color=MOVIE_THEME["深蓝"]),
        title_font=dict(size=18, color=MOVIE_THEME["深蓝"])
    )
    st.plotly_chart(fig_compare, width='stretch')
    
    # 2. 保留率文字描述（卡片式设计）- 使用紫色渐变框
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #F8F8FF, #F5F5DC); padding: 20px; border-radius: 15px; margin: 20px 0; border: 2px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
        <h4 style="color: {MOVIE_THEME['深蓝']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 10px; font-family: 'Georgia', serif;">📊 各数据集清洗保留率</h4>
    """, unsafe_allow_html=True)
    
    # 创建三列展示保留率
    cols = st.columns(3)
    for idx, (col, (_, row)) in enumerate(zip(cols, clean_stats_df.iterrows())):
        with col:
            # 卡片式设计 - 使用白色卡片，与其他框一致
            retention_color = "#2E8B57" if row['保留率(%)'] > 95 else "#FFA500" if row['保留率(%)'] > 90 else "#FF6B6B"
            st.markdown(f"""
            <div style="text-align: center; padding: 15px; background: white; border-radius: 10px; border-top: 4px solid {retention_color}; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 10px; border: 1px solid #E0E0E0;">
                <h5 style="color: {MOVIE_THEME['深蓝']}; margin: 0 0 10px 0; font-family: 'Georgia', serif;">{row['数据集']}</h5>
                <div style="font-size: 1.8em; font-weight: bold; color: {retention_color};">{row['保留率(%)']}%</div>
                <div style="font-size: 0.9em; color: #666; margin-top: 5px;">
                    清洗前: {row['清洗前数量']:,} → 清洗后: {row['清洗后数量']:,}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # 3. 核心清洗动作（卡片式展示）- 使用紫色渐变框
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #F8F8FF, #F5F5DC); padding: 20px; border-radius: 15px; margin: 20px 0; border: 2px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
        <h4 style="color: {MOVIE_THEME['深蓝']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 10px; font-family: 'Georgia', serif;">🔧 核心清洗动作</h4>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3, gap="medium")
    with col1:
        st.markdown(f"""
        <div style="background-color: white; padding: 15px; border-radius: 10px; border-left: 5px solid {MOVIE_THEME['深蓝']}; box-shadow: 0 2px 4px rgba(0,0,0,0.1); height: 100%; border: 1px solid #E0E0E0;">
            <h5 style="color: {MOVIE_THEME['深蓝']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 5px;">📝 缺失值处理</h5>
            <ul style="color: #555; padding-left: 20px;">
                <li>填充：简介→无简介、标签→无标签</li>
                <li>填充：性别→未知、出生地→未知</li>
                <li>删除：无ID/姓名/核心字段的记录</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div style="background-color: white; padding: 15px; border-radius: 10px; border-left: 5px solid {MOVIE_THEME['金色']}; box-shadow: 0 2px 4px rgba(0,0,0,0.1); height: 100%; border: 1px solid #E0E0E0;">
            <h5 style="color: {MOVIE_THEME['金色']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['深蓝']}; padding-bottom: 5px;">🎯 数据标准化</h5>
            <ul style="color: #555; padding-left: 20px;">
                <li>电影类型：动作片→动作、科幻片→科幻</li>
                <li>国家/地区：中国大陆→中国、USA→美国</li>
                <li>格式统一：生日转为datetime格式</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div style="background-color: white; padding: 15px; border-radius: 10px; border-left: 5px solid {MOVIE_THEME['幕布红']}; box-shadow: 0 2px 4px rgba(0,0,0,0.1); height: 100%; border: 1px solid #E0E0E0;">
            <h5 style="color: {MOVIE_THEME['幕布红']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 5px;">⚡ 质量优化</h5>
            <ul style="color: #555; padding-left: 20px;">
                <li>异常值：评价人数≥10</li>
                <li>去重：按关键字段（名+年份/ID）去重</li>
                <li>关联校验：仅保留有效电影-影人关系</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    st.divider()

# -------------------------- 核心可视化 --------------------------
def visualize_field_stats(clean_df, decade_genre_data):
    # 紫色渐变标题框
    st.markdown(f"""
    <div style="background: linear-gradient(90deg, {MOVIE_THEME['深蓝']}, {MOVIE_THEME['胶片紫']}); padding: 15px; border-radius: 10px; margin: 20px 0; border-left: 5px solid {MOVIE_THEME['金色']};">
        <h3 style="color: white; margin: 0; text-align: center; font-family: 'Georgia', serif;">📈 核心字段统计分析</h3>
    </div>
    """, unsafe_allow_html=True)

    # 1. 年份分布（折线图）- 显示所有年份
    # 紫色渐变框
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #F8F8FF, #F5F5DC); padding: 15px; border-radius: 10px; margin: 15px 0; border: 2px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
        <h4 style="color: {MOVIE_THEME['深蓝']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 8px;">📅 电影年份分布趋势</h4>
    """, unsafe_allow_html=True)
    
    if not clean_df.empty:
        year_count = clean_df["year"].value_counts().sort_index().reset_index()
        year_count.columns = ["年份", "电影数量"]
        fig_year = px.line(
            year_count,
            x="年份",
            y="电影数量",
            title="电影年份分布趋势（所有年份）",
            color_discrete_sequence=[MOVIE_THEME["深蓝"]],
            labels={"电影数量": "数量"},
            template="plotly_white",
            markers=True
        )
        fig_year.update_traces(
            line=dict(width=3), 
            marker=dict(size=4, color=MOVIE_THEME["幕布红"])
        )
        fig_year.update_layout(
            height=500,
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(color=MOVIE_THEME["深蓝"]),
            title_font=dict(size=18, color=MOVIE_THEME["深蓝"])
        )
        st.plotly_chart(fig_year, width='stretch')
    else:
        st.warning("⚠️ 暂无年份数据可展示")
    
    st.markdown("</div>", unsafe_allow_html=True)

    # 2. 年代选择器 - 使用会话状态
    # 紫色渐变框
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #F8F8FF, #F5F5DC); padding: 15px; border-radius: 10px; margin: 15px 0; border: 2px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
        <h4 style="color: {MOVIE_THEME['深蓝']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 8px;">🎭 各年代电影类型分布</h4>
    """, unsafe_allow_html=True)
    
    decade_options = list(DECADE_MAP.keys()) + [ALL_DECADE_OPTION]
    
    # 使用会话状态来保存选择
    selected_decade = st.select_slider(
        "选择年代（拖动切换）",
        options=decade_options,
        value=st.session_state.selected_decade,
        format_func=lambda x: f"{x}年代" if x != ALL_DECADE_OPTION else x,
        key="decade_slider"
    )
    
    # 更新会话状态
    st.session_state.selected_decade = selected_decade

    # 3. 获取过滤后的类型数据
    genre_data = decade_genre_data.get(selected_decade, pd.DataFrame())
    if genre_data.empty:
        st.info(f"ℹ️ {selected_decade}暂无电影数据")
        st.markdown("</div>", unsafe_allow_html=True)
        return
    genre_data = genre_data.sort_values("数量", ascending=False)

    # 4. 双图布局（玫瑰图+占比图）
    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown(f"<h5 style='text-align: center; color: {MOVIE_THEME['深蓝']};'>🎯 类型分布玫瑰图</h5>", unsafe_allow_html=True)
        # 玫瑰图（包含所有类型）
        fig_rose = go.Figure()
        fig_rose.add_trace(go.Barpolar(
            r=genre_data["占比(%)"],
            theta=genre_data["类型"],
            width=1,
            marker=dict(
                color=[GENRE_COLORS.get(g, "#999999") for g in genre_data["类型"]],
                line_color="white",
                line_width=2
            ),
            hoverinfo="text",
            text=[f"{g}<br>数量：{c}<br>占比：{p}%" for g, c, p in zip(genre_data["类型"], genre_data["数量"], genre_data["占比(%)"])]
        ))
        fig_rose.update_layout(
            title=f"{selected_decade}电影类型分布",
            polar=dict(
                radialaxis=dict(visible=True, range=[0, genre_data["占比(%)"].max()*1.1], 
                              title="占比(%)", color=MOVIE_THEME["深蓝"]),
                angularaxis=dict(tickfont_size=12, direction="clockwise", color=MOVIE_THEME["深蓝"])
            ),
            showlegend=False,
            height=600,
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(color=MOVIE_THEME["深蓝"]),
            title_font=dict(size=18, color=MOVIE_THEME["深蓝"])
        )
        st.plotly_chart(fig_rose, width='stretch')
    
    with col2:
        st.markdown(f"<h5 style='text-align: center; color: {MOVIE_THEME['深蓝']};'>📊 类型占比柱状图</h5>", unsafe_allow_html=True)
        # 占比柱状图（包含所有类型）- 修复数量显示问题
        fig_bar = px.bar(
            genre_data,
            x="类型",
            y="占比(%)",
            color="类型",
            color_discrete_map={**GENRE_COLORS, **{g: "#999999" for g in genre_data["类型"] if g not in GENRE_COLORS}},
            title=f"{selected_decade}电影类型占比",
            labels={"占比(%)": "占比(%)"},
            template="plotly_white"
        )
        fig_bar.update_layout(
            height=600,
            xaxis_tickangle=-45,
            plot_bgcolor='white',
            paper_bgcolor='white',
            xaxis=dict(
                color=MOVIE_THEME["深蓝"],
                showticklabels=False,  # 不显示横坐标标签
                showgrid=False,
                title=None
            ),
            yaxis=dict(color=MOVIE_THEME["深蓝"]),
            font=dict(color=MOVIE_THEME["深蓝"]),
            title_font=dict(size=18, color=MOVIE_THEME["深蓝"])
        )
        # 修复：使用正确的数量数据
        fig_bar.update_traces(
            hovertemplate="类型：%{x}<br>占比：%{y}%<br>数量：%{customdata}",
            customdata=genre_data["数量"]
        )
        st.plotly_chart(fig_bar, width='stretch')
    
    st.markdown("</div>", unsafe_allow_html=True)

    # 5. 国家/地区分布（TOP20，无其他）
    # 紫色渐变框
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #F8F8FF, #F5F5DC); padding: 15px; border-radius: 10px; margin: 15px 0; border: 2px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
        <h4 style="color: {MOVIE_THEME['深蓝']}; margin-top: 0; border-bottom: 2px solid {MOVIE_THEME['金色']}; padding-bottom: 8px;">🌍 国家/地区分布TOP20</h4>
    """, unsafe_allow_html=True)
    
    if not clean_df.empty:
        country_count = clean_df["country"].value_counts().head(20).reset_index()
        country_count.columns = ["国家/地区", "电影数量"]
        fig_country = px.bar(
            country_count,
            x="国家/地区",
            y="电影数量",
            color="国家/地区",
            color_discrete_sequence=[MOVIE_THEME["深蓝"], MOVIE_THEME["金色"], MOVIE_THEME["幕布红"], 
                                    MOVIE_THEME["胶片紫"], MOVIE_THEME["高亮青"]] * 4,
            title="电影数量TOP20国家/地区",
            template="plotly_white"
        )
        fig_country.update_layout(
            height=600,
            xaxis_tickangle=-45,
            plot_bgcolor='white',
            paper_bgcolor='white',
            xaxis=dict(color=MOVIE_THEME["深蓝"]),
            yaxis=dict(color=MOVIE_THEME["深蓝"], range=[0, country_count["电影数量"].max()*1.1]),
            font=dict(color=MOVIE_THEME["深蓝"]),
            title_font=dict(size=18, color=MOVIE_THEME["深蓝"])
        )
        st.plotly_chart(fig_country, width='stretch')
    else:
        st.warning("⚠️ 暂无国家/地区数据可展示")
    
    st.markdown("</div>", unsafe_allow_html=True)

# # 6. 评分 vs 评分人数分布（原始尺度和对数尺度）- 修复版
#     # 准备数据
#     rating_data = clean_df[["rating", "ratingsum"]].copy().dropna()
#     # 6.4 新增：评分 vs 评分人数分布（原始尺度和对数尺度）
#     st.markdown(f"<h5 style='text-align: center; color: {MOVIE_THEME['深蓝']}; margin-top: 40px;'>📈 评分 vs 评分人数分布对比</h5>", unsafe_allow_html=True)
    
#     col5, col6 = st.columns(2, gap="large")
    
#     with col5:
#         # 原始分布：评分 vs 评分人数（横坐标单位：1e6）
#         fig_raw_dist = px.scatter(
#             rating_data.sample(min(2000, len(rating_data))),
#             x="ratingsum",
#             y="rating",
#             title="原始分布：评分 vs 评分人数",
#             labels={
#                 "ratingsum": "评分人数 (×10⁶)",
#                 "rating": "评分"
#             },
#             color_discrete_sequence=[MOVIE_THEME["深蓝"]],
#             opacity=0.5,
#             size_max=8
#         )
        
#         # 设置X轴范围：0-1.25e6
#         max_ratingsum = rating_data["ratingsum"].max()
#         x_max = min(1.25e6, max_ratingsum * 1.1)  # 限制最大显示范围
        
#         fig_raw_dist.update_layout(
#             height=500,
#             plot_bgcolor='white',
#             paper_bgcolor='white',
#             font=dict(color=MOVIE_THEME["深蓝"]),
#             title_font=dict(size=16, color=MOVIE_THEME["深蓝"]),
#             xaxis=dict(
#                 title="评分人数 (×10⁶)",
#                 range=[-0.1e6, x_max],
#                 tickmode='array',
#                 tickvals=[0, 0.25e6, 0.5e6, 0.75e6, 1.0e6, 1.25e6],
#                 ticktext=['0.00', '0.25', '0.50', '0.75', '1.00', '1.25'],
#                 gridcolor='lightgray'
#             ),
#             yaxis=dict(
#                 title="评分",
#                 range=[0, 10],
#                 dtick=2,
#                 gridcolor='lightgray'
#             ),
#             showlegend=False
#         )
        
#         # 添加密度热力图效果
#         fig_raw_dist.update_traces(
#             marker=dict(
#                 size=4,
#                 opacity=0.3,
#                 line=dict(width=0)
#             )
#         )
        
#         st.plotly_chart(fig_raw_dist, width=True)
        
#         # 原始分布统计
#         st.markdown(f"""
#         <div style="background: white; padding: 15px; border-radius: 10px; border: 1px solid #E0E0E0; margin-top: 20px;">
#             <h6 style="color: {MOVIE_THEME['深蓝']}; margin-top: 0; border-bottom: 1px solid #E0E0E0; padding-bottom: 8px;">📊 原始分布特征</h6>
#             <ul style="color: #555; padding-left: 20px; margin-top: 10px;">
#                 <li><strong>极度集中</strong>：大多数电影评价人数少于25万</li>
#                 <li><strong>长尾分布</strong>：少数电影获得极高评价人数</li>
#                 <li><strong>评分分布</strong>：大部分评分集中在6-8分区间</li>
#                 <li><strong>稀疏区域</strong>：高评价人数区间的电影数量稀疏</li>
#             </ul>
#         </div>
#         """, unsafe_allow_html=True)
    
#     with col6:
#         # 对数变换后：评分 vs Log(评分人数)
#         # 计算对数变换
#         rating_data_log = rating_data.copy()
#         rating_data_log['log_ratingsum'] = np.log10(rating_data_log['ratingsum'] + 1)
        
#         fig_log_dist = px.scatter(
#             rating_data_log.sample(min(2000, len(rating_data_log))),
#             x="log_ratingsum",
#             y="rating",
#             title="对数变换后：评分 vs Log(评分人数)",
#             labels={
#                 "log_ratingsum": "Log(评分人数)",
#                 "rating": "评分"
#             },
#             color_discrete_sequence=[MOVIE_THEME["胶片紫"]],
#             opacity=0.5,
#             size_max=8
#         )
        
#         # 设置X轴范围：显示典型的log10范围
#         log_min = rating_data_log['log_ratingsum'].min()
#         log_max = rating_data_log['log_ratingsum'].max()
        
#         fig_log_dist.update_layout(
#             height=500,
#             plot_bgcolor='white',
#             paper_bgcolor='white',
#             font=dict(color=MOVIE_THEME["深蓝"]),
#             title_font=dict(size=16, color=MOVIE_THEME["深蓝"]),
#             xaxis=dict(
#                 title="Log(评分人数)",
#                 range=[max(1, log_min-0.5), min(8, log_max+0.5)],  # 典型的log10范围
#                 gridcolor='lightgray',
#                 tickmode='linear',
#                 dtick=1
#             ),
#             yaxis=dict(
#                 title="评分",
#                 range=[0, 10],
#                 dtick=2,
#                 gridcolor='lightgray'
#             ),
#             showlegend=False
#         )
        
#         # 添加密度热力图效果
#         fig_log_dist.update_traces(
#             marker=dict(
#                 size=4,
#                 opacity=0.3,
#                 line=dict(width=0)
#             )
#         )
        
#         # 添加垂直网格线，便于阅读log值对应的实际人数
#         log_values = [2, 3, 4, 5, 6]  # log10(100)到log10(1,000,000)
#         for log_val in log_values:
#             fig_log_dist.add_vline(
#                 x=log_val,
#                 line_dash="dash",
#                 line_color="lightgray",
#                 line_width=1,
#                 opacity=0.5
#             )
        
#         # 添加log值对应的实际人数标注
#         annotations = []
#         for log_val in log_values:
#             annotations.append(dict(
#                 x=log_val,
#                 y=0.5,
#                 text=f"10^{log_val}",
#                 showarrow=False,
#                 xanchor='center',
#                 yanchor='top',
#                 font=dict(size=10, color="gray")
#             ))
        
#         fig_log_dist.update_layout(annotations=annotations)
        
#         st.plotly_chart(fig_log_dist, width=True)
    
# -------------------------- 数据清洗页面 --------------------------
def data_cleaning_page():
    """数据清洗页面"""
    # 艺术感标题 - 使用更华丽的紫色渐变
    st.markdown("""
    <div style="text-align: center; padding: 30px 0; background: linear-gradient(135deg, #1C2B4A 0%, #6A5ACD 100%); 
                border-radius: 20px; margin-bottom: 30px; position: relative; box-shadow: 0 8px 16px rgba(0,0,0,0.2);">
        <div style="position: absolute; top: 0; left: 0; width: 100%; height: 5px; background: linear-gradient(90deg, #D4AF37, #6A5ACD); border-radius: 20px 20px 0 0;"></div>
        <h1 style="color: #D4AF37; font-family: 'Georgia', serif; font-size: 3em; margin: 0; 
                   text-shadow: 2px 2px 4px rgba(0,0,0,0.5);">🎬 CineData Studio</h1>
        <p style="color: #F5F5DC; font-size: 1.2em; margin-top: 10px; font-style: italic;">
            电影数据清洗与质量验证中心
        </p>
        <div style="position: absolute; bottom: -15px; left: 50%; transform: translateX(-50%); 
                    width: 200px; height: 3px; background: linear-gradient(90deg, #D4AF37, #6A5ACD); 
                    border-radius: 2px;"></div>
    </div>
    """, unsafe_allow_html=True)
    
    # 如果已经完成清洗，直接显示结果
    if st.session_state.cleaning_done and st.session_state.clean_result:
        clean_result = st.session_state.clean_result
        
        # 模块展示顺序
        show_clean_summary(clean_result["clean_stats_df"])
        show_cleaning_details(clean_result)
        
        # 缺失值展示（三个数据集分别展示）
        # 三颗星星装饰
        st.markdown("""
        <div style="text-align: center; margin: 30px 0;">
            <span style="color: #6A5ACD; font-size: 1.5em;">✦ ✦ ✦</span>
        </div>
        """, unsafe_allow_html=True)
        
        # 数据集选择器 - 使用会话状态
        # 紫色渐变标题框
        st.markdown(f"""
        <div style="background: linear-gradient(90deg, {MOVIE_THEME['深蓝']}, {MOVIE_THEME['胶片紫']}); padding: 15px; border-radius: 10px; margin: 20px 0; border-left: 5px solid {MOVIE_THEME['金色']};">
            <h3 style="color: white; margin: 0; text-align: center; font-family: 'Georgia', serif;">📊 原始数据缺失情况分析</h3>
        </div>
        """, unsafe_allow_html=True)
        
        dataset_option = st.selectbox(
            "选择要分析的数据集",
            ["电影数据", "影人数据", "关系数据"],
            index=["电影数据", "影人数据", "关系数据"].index(st.session_state.dataset_option),
            key="dataset_selector",
            help="选择要查看缺失情况的数据集"
        )
        
        # 更新会话状态
        st.session_state.dataset_option = dataset_option
        
        all_missing_dfs = {
            "电影数据": clean_result["movie"]["missing"],
            "影人数据": clean_result["person"]["missing"],
            "关系数据": clean_result["relationship"]["missing"]
        }
        
        missing_df = all_missing_dfs[dataset_option]
        show_missing_data(missing_df)
        
        # 核心可视化
        # 三颗星星装饰
        st.markdown("""
        <div style="text-align: center; margin: 30px 0;">
            <span style="color: #D4AF37; font-size: 1.5em;">✦ ✦ ✦</span>
        </div>
        """, unsafe_allow_html=True)
        
        visualize_field_stats(clean_result["movie"]["clean"], clean_result["decade_genre_data"])
        
        # 完成提示 - 使用紫色渐变框
        st.markdown(f"""
        <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #F8F8FF, #F5F5DC); 
                    border-radius: 15px; border: 2px solid {MOVIE_THEME['胶片紫']}; margin-top: 30px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            <h4 style="color: {MOVIE_THEME['深蓝']}; margin: 0; font-family: 'Georgia', serif;">✅ 数据清洗流程已完成</h4>
            <p style="color: #666; margin-top: 10px;">
                高质量的数据是进行深入分析的基础，现在可以进入其他分析模块了！
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # # 评分人数分布交互式散点图与洞察

        # st.divider()
        # st.markdown(f"""
        # <div style="background: linear-gradient(90deg, {MOVIE_THEME['深蓝']}, {MOVIE_THEME['胶片紫']}); padding: 15px; border-radius: 10px; margin: 30px 0; border-left: 5px solid {MOVIE_THEME['金色']};">
        #     <h3 style="color: white; margin: 0; text-align: center; font-family: 'Georgia', serif;">📊 评分人数分布：极度右偏的“长尾”现象</h3>
        # </div>
        # """, unsafe_allow_html=True)
        # import numpy as np
        # import plotly.graph_objs as go
        # movie_df = clean_result["movie"]["clean"]

        # # 选择原始/对数视图

        # scatter_mode = st.radio(
        #     "选择可视化方式：",
        #     ("原始分布：评分 vs 评分人数", "对数变换后：评分 vs Log(评分人数)"),
        #     horizontal=True
        # )
        # if scatter_mode == "原始分布：评分 vs 评分人数":
        #     fig = go.Figure(
        #         go.Scattergl(
        #             x=movie_df['ratingsum'],
        #             y=movie_df['rating'],
        #             mode='markers',
        #             marker=dict(color=MOVIE_THEME['深蓝'], opacity=0.18, size=5),
        #             text=movie_df['name'] if 'name' in movie_df.columns else None,
        #             hovertemplate='电影: %{text}<br>评分人数: %{x}<br>评分: %{y}' if 'name' in movie_df.columns else '评分人数: %{x}<br>评分: %{y}'
        #         )
        #     )
        #     fig.update_layout(
        #         xaxis_title='评分人数',
        #         yaxis_title='评分',
        #         title='原始分布：评分 vs 评分人数',
        #         height=500,
        #         font=dict(color=MOVIE_THEME['深蓝']),
        #         title_font=dict(size=18, color=MOVIE_THEME['深蓝'])
        #     )
        # else:
        #     fig = go.Figure(
        #         go.Scattergl(
        #             x=np.log1p(movie_df['ratingsum']),
        #             y=movie_df['rating'],
        #             mode='markers',
        #             marker=dict(color=MOVIE_THEME['胶片紫'], opacity=0.18, size=5),
        #             text=movie_df['name'] if 'name' in movie_df.columns else None,
        #             hovertemplate='电影: %{text}<br>Log(评分人数): %{x}<br>评分: %{y}' if 'name' in movie_df.columns else 'Log(评分人数): %{x}<br>评分: %{y}'
        #         )
        #     )
        #     fig.update_layout(
        #         xaxis_title='Log(评分人数)',
        #         yaxis_title='评分',
        #         title='对数变换后：评分 vs Log(评分人数)',
        #         height=500,
        #         font=dict(color=MOVIE_THEME['深蓝']),
        #         title_font=dict(size=18, color=MOVIE_THEME['深蓝'])
        #     )

        # st.plotly_chart(fig, width=True)
        # st.info("""
        # **有趣发现：**
        # - 评分人数分布极度右偏，90%的电影都沉睡在无人问津的“长尾”中。
        # - 但在这些长尾中，隐藏着一批评分极高但热度极低的电影，它们是影坛的“失踪人口”。
        # - 挖掘这些电影，不仅是算法的需求，更是对艺术尊严的打捞。
        # """)
        # return
    
    # 加载状态动画
    with st.spinner("🎥 正在加载电影数据，请稍候..."):
        movie_raw, person_raw, rel_raw = load_raw_data()
    
    # 三颗星星装饰分隔符
    st.markdown("""
    <div style="text-align: center; margin: 30px 0;">
        <span style="color: #D4AF37; font-size: 1.5em;">✦ ✦ ✦</span>
    </div>
    """, unsafe_allow_html=True)
    
    # 开始清洗按钮
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 开始数据清洗", type="primary", width='stretch'):
            with st.spinner("🧹 正在清洗数据..."):
                clean_result = clean_all_data(movie_raw, person_raw, rel_raw)
                
                # 保存到会话状态
                st.session_state.clean_result = clean_result
                st.session_state.cleaning_done = True
                
                # 使用rerun重新加载页面以显示结果
                st.rerun()
        else:
            # 初始展示 - 使用紫色渐变框
            st.markdown(f"""
            <div style="text-align: center; padding: 40px; background: linear-gradient(135deg, #F8F8FF, #F5F5DC); 
                        border-radius: 15px; border: 2px solid {MOVIE_THEME['胶片紫']}; margin-top: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <h3 style="color: {MOVIE_THEME['深蓝']}; margin-bottom: 20px; font-family: 'Georgia', serif;">🎥 欢迎来到数据清洗中心</h3>
                <p style="color: #666; line-height: 1.6;">
                    这里将对电影、影人、关系三大数据集进行深度清洗与质量验证。<br>
                    通过智能算法识别并处理缺失值、重复记录、无效关联等问题，<br>
                    确保数据质量，为后续分析提供可靠基础。
                </p>
                <div style="margin-top: 30px;">
                    <div style="display: inline-block; padding: 10px 20px; background: {MOVIE_THEME['深蓝']}; 
                                color: white; border-radius: 8px; margin: 0 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.2);">
                        🎬 电影数据: 31,441 条
                    </div>
                    <div style="display: inline-block; padding: 10px 20px; background: {MOVIE_THEME['胶片紫']}; 
                                color: white; border-radius: 8px; margin: 0 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.2);">
                        👤 影人数据: 127,859 条
                    </div>
                    <div style="display: inline-block; padding: 10px 20px; background: {MOVIE_THEME['金色']}; 
                                color: white; border-radius: 8px; margin: 0 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.2);">
                        🔗 关系数据: 471,229 条
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)


# -------------------------- 电影聚类页面 --------------------------
def movie_clustering_page():
    """电影聚类页面"""
    # 电影聚类分析页面
    st.markdown(f"""
    <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, {MOVIE_THEME['深蓝']}, {MOVIE_THEME['胶片紫']}); border-radius: 15px; margin-bottom: 20px;">
        <h1 style="color: {MOVIE_THEME['金色']}; margin: 0;">📊 电影聚类分析 (K=3)</h1>
        <p style="color: white;">识别：冷门神作 vs 大众经典 vs 平庸之作</p>
    </div>
    """, unsafe_allow_html=True)

    # 1. 获取清洗后的电影数据
    if 'clean_result' not in st.session_state or st.session_state.clean_result is None:
        st.warning("⚠️ 请先在【数据清洗中心】完成数据清洗！")
        return
    movies = st.session_state.clean_result['movie']['clean'].copy()

    # 2. 准备特征数据
    feature_cols = ['rating', 'ratingsum', 'year']
    X = movies[feature_cols].copy()
    X['log_ratingsum'] = np.log1p(X['ratingsum'])
    X = X.fillna(X.mean())

    # 3. 数据标准化
    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X[['rating', 'log_ratingsum', 'year']])

    # 4. K-Means 聚类
    from sklearn.cluster import KMeans
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    raw_labels = kmeans.fit_predict(X_scaled)
    movies['log_ratingsum'] = X['log_ratingsum']

    # 5. 聚类统计表（先用原始label）
    movies['cluster_label'] = raw_labels
    cluster_stats = movies.groupby('cluster_label')[['rating', 'ratingsum', 'year']].mean()
    cluster_stats['count'] = movies.groupby('cluster_label')['rating'].count()

    # 6. 自动识别冷门神作 (评分高，热度低)
    target_clusters = cluster_stats[
        (cluster_stats['rating'] > movies['rating'].mean()) &
        (cluster_stats['ratingsum'] < movies['ratingsum'].mean())
    ].index
    target_cluster = target_clusters[0] if len(target_clusters) > 0 else None

    # 7. 重新映射label，保证冷门神作为0，大众经典为2，其余为1
    if target_cluster is not None:
        # 识别大众经典（高分高热）
        classic_clusters = cluster_stats[
            (cluster_stats['rating'] > movies['rating'].mean()) &
            (cluster_stats['ratingsum'] >= movies['ratingsum'].mean())
        ].index
        classic_cluster = classic_clusters[0] if len(classic_clusters) > 0 else None
        # 其余为1
        other_labels = [l for l in sorted(cluster_stats.index) if l not in [target_cluster, classic_cluster]]
        new_label_map = {}
        if target_cluster is not None:
            new_label_map[target_cluster] = 0
        if classic_cluster is not None:
            new_label_map[classic_cluster] = 2
        if other_labels:
            new_label_map[other_labels[0]] = 1
        movies['cluster_label'] = movies['cluster_label'].map(new_label_map)
        # 重新生成统计表
        cluster_stats = movies.groupby('cluster_label')[['rating', 'ratingsum', 'year']].mean()
        cluster_stats['count'] = movies.groupby('cluster_label')['rating'].count()
        target_cluster = 0

    import plotly.express as px
    col1, col2 = st.columns([2, 1])
    with col1:
        # 交互式散点图 (Plotly)
        fig = px.scatter(
            movies, x='log_ratingsum', y='rating', color=movies['cluster_label'].astype(str),
            title='聚类结果分布：评分 vs 热度(Log)',
            labels={'log_ratingsum': 'Log(评分人数)', 'rating': '评分', 'color': '簇 ID'},
            color_discrete_sequence=[MOVIE_THEME['高亮青'], MOVIE_THEME['金色'], MOVIE_THEME['胶片紫']],
            hover_data=['name', 'year'] if 'name' in movies.columns and 'year' in movies.columns else None
        )
        fig.update_layout(height=500, template="plotly_white")
        st.plotly_chart(fig, width='stretch')

    with col2:
        st.markdown(f"""
        <div style="background: white; padding: 15px; border-radius: 10px; border-left: 5px solid {MOVIE_THEME['胶片紫']}; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            <h4 style="color: {MOVIE_THEME['深蓝']};">聚类统计中心</h4>
        </div>
        """, unsafe_allow_html=True)
        st.dataframe(cluster_stats, width='stretch')
        if target_cluster is not None:
            st.info(f"🤖 自动识别：**Cluster {target_cluster}** 具有高分低热特征，判定为 **“冷门神作”**。")
        else:
            st.warning("未能自动识别出 '冷门神作' 簇，请检查数据分布。")

    # 8. 保存聚类结果
    movies.to_csv('movies_with_clusters.csv', index=False)
    st.info("已保存带有聚类结果的数据文件：movies_with_clusters.csv")

# -------------------------- 影人关联网页面 --------------------------
def person_network_page():
    """影人关联网页面"""
    import pandas as pd
    import networkx as nx
    import plotly.graph_objects as go

    # 1. 加载数据（优先用内存中的清洗结果和聚类结果）
    if 'clean_result' not in st.session_state or st.session_state.clean_result is None:
        st.warning("⚠️ 请先在【数据清洗中心】完成数据清洗！")
        return
    # 关系数据
    relationships = st.session_state.clean_result['relationship']['raw'].copy()
    # 聚类结果
    try:
        movies_with_clusters = pd.read_csv('movies_with_clusters.csv')
    except Exception:
        st.error("⚠️ 未找到 movies_with_clusters.csv，请先完成电影聚类分析并保存结果！")
        return
    # 影人数据
    person = st.session_state.clean_result['person']['raw'].copy()
    
    st.markdown(f"""
        <div style="text-align: center; padding: 30px 0; background: linear-gradient(135deg, {MOVIE_THEME['深蓝']} 0%, {MOVIE_THEME['胶片紫']} 100%); border-radius: 20px; margin-bottom: 30px; position: relative; box-shadow: 0 8px 16px rgba(0,0,0,0.2);">
            <h1 style="color: {MOVIE_THEME['金色']}; font-family: 'Georgia', serif; font-size: 2.5em; margin: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.5);">🕸️ 影人协作网络图谱</h1>
            <p style="color: #F5F5DC; font-size: 1.1em; margin-top: 10px; font-style: italic;">冷门神作 vs. 大众经典：透视圈层背后的全才网络</p>
        </div>
        """, unsafe_allow_html=True)

    # 2. 筛选两个簇的数据
    target_clusters = [0, 2]
    relevant_movies = movies_with_clusters[movies_with_clusters['cluster_label'].isin(target_clusters)]
    relevant_movie_ids = relevant_movies['id'].tolist()
    relevant_relations = relationships[relationships['movie_id'].isin(relevant_movie_ids)]

    # 3. 构建协作关系
    @st.cache_data
    def build_network_edges(df_relations, edge_min_count=3, max_edges=200):
        movie_groups = df_relations.groupby('movie_id')
        edges = []
        for _, group in movie_groups:
            people = group['person_id'].tolist()
            for i in range(len(people)):
                for j in range(i + 1, len(people)):
                    edges.append(tuple(sorted((people[i], people[j]))))
        edge_counts = pd.Series(edges).value_counts()
        core_edges = edge_counts[edge_counts > edge_min_count]
        if len(core_edges) > max_edges:
            core_edges = core_edges.head(max_edges)
        return core_edges

    # 参数设置
    edge_min = st.sidebar.slider("最小合作次数 (过滤弱连接)", 1, 10, 3)
    max_e = st.sidebar.slider("显示最大边数", 50, 500, 150)

    core_edges = build_network_edges(relevant_relations, edge_min, max_e)

    # 4. 构建 NetworkX 图形
    G = nx.Graph()
    for (p1, p2), weight in core_edges.items():
        G.add_edge(p1, p2, weight=weight)

    # 剔除孤立点
    isolates = list(nx.isolates(G))
    G.remove_nodes_from(isolates)

    # 计算布局 (仅针对有连线的节点)
    if len(G.nodes()) > 0:
        pos = nx.spring_layout(G, k=0.15, seed=42)
        centrality = nx.degree_centrality(G)
        name_map = person.set_index('id')['name'].to_dict()

        # 确定节点所属的 Cluster
        def get_node_color_and_info(node_id):
            node_movies = relevant_relations[relevant_relations['person_id'] == node_id]
            clusters = relevant_movies[relevant_movies['id'].isin(node_movies['movie_id'])]['cluster_label'].unique()
            if len(clusters) > 1:
                return 'gold', '全才'
            elif 0 in clusters:
                return '#7D3C98', '冷门神作圈'
            elif 2 in clusters:
                return "#F5532B", '大众经典圈'  # 深红色
            return 'gray', '其他'

        # 5. 绘图数据准备
        node_x, node_y, node_color, node_text = [], [], [], []
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            color, group_name = get_node_color_and_info(node)
            node_color.append(color)
            node_text.append(f"{name_map.get(node, node)} ({group_name})")

        edge_x, edge_y = [], []
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

        # 6. 渲染 Plotly
        fig = go.Figure()
        # 绘制连线
        fig.add_trace(go.Scatter(x=edge_x, y=edge_y, line=dict(width=0.5, color='#888'), hoverinfo='none', mode='lines'))
        # 节点
        fig.add_trace(go.Scatter(
            x=node_x, 
            y=node_y, 
            mode='markers', 
            hoverinfo='text',
            marker=dict(
                size=[centrality[n]*120 + 12 for n in G.nodes()], 
                color=node_color, 
                line_width=1.5,
                line=dict(color='white')
            ),
            hovertext=node_text
        ))
        fig.update_layout(
            showlegend=False, 
            height=750, 
            template="plotly_dark",
            margin=dict(b=0, l=0, r=0, t=40),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            hoverlabel=dict(bgcolor="black", font_size=13, font_family="Rockwell")
        )

        # 7. 布局展示
        col1, col2 = st.columns([3, 1])
        with col1:
            st.plotly_chart(fig, width='stretch')
            st.info("💡 颜色说明：🟣 紫色 = 冷门神作核心； 🟥 红色 = 大众经典核心； 🟡 金色 = 跨界全才")
        with col2:
            st.subheader("👤 人物详情档案")
            search_list = ["请选择"] + [name_map.get(n, n) for n in G.nodes()]
            selected_name = st.selectbox("搜索网络中的影人：", sorted(search_list))
            if selected_name != "请选择":
                rev_name_map = {v: k for k, v in name_map.items() if v in [name_map.get(n) for n in G.nodes()]}
                sid = rev_name_map.get(selected_name)
                if sid:
                    p_info = person[person['id'] == sid].iloc[0]
                    st.write(f"**姓名**: {p_info['name']}")
                    summary = str(p_info['summary']) if not pd.isna(p_info['summary']) else "暂无简介"
                    st.write(f"**简介**: {summary[:300]}...")
                    st.write("---")
                    st.write("**参与的重点电影：**")
                    p_movies_ids = relationships[relationships['person_id'] == sid]['movie_id'].unique()
                    p_movies = movies_with_clusters[movies_with_clusters['id'].isin(p_movies_ids)]
                    for _, m in p_movies.iterrows():
                        c_name = "冷门神作" if m['cluster_label'] == 0 else ("大众经典" if m['cluster_label'] == 2 else "其他")
                        st.markdown(f" - {m['name']} ({m['year']}) [{c_name}]")
    else:
        st.warning("当前筛选条件下未发现足够紧密的合作网络，请尝试调低‘最小合作次数’或增加‘最大边数’。")

# -------------------------- 词云 & 关联规则页面 --------------------------
def cloud_apriori_page():
    import pandas as pd
    import streamlit as st
    from mlxtend.frequent_patterns import apriori, association_rules
    from ast import literal_eval
    from sklearn.preprocessing import MultiLabelBinarizer
    import matplotlib.pyplot as plt
    from wordcloud import WordCloud

    # 1. 载入数据
    @st.cache_data
    def load_cluster_data():
        df = pd.read_csv('movies_with_clusters.csv')
        df['tags'] = df['tags'].fillna("[]").apply(literal_eval)
        return df

    movies_with_clusters = load_cluster_data()

    st.markdown(f"""
    <div style="text-align: center; padding: 30px 0; background: linear-gradient(135deg, {MOVIE_THEME['深蓝']} 0%, {MOVIE_THEME['胶片紫']} 100%); border-radius: 20px; margin-bottom: 30px; position: relative; box-shadow: 0 8px 16px rgba(0,0,0,0.2);">
        <h1 style="color: {MOVIE_THEME['金色']}; font-family: 'Georgia', serif; font-size: 2.5em; margin: 0; text-shadow: 2px 2px 4px rgba(0,0,0,0.5);">☁️ 词云 & 关联规则</h1>
        <p style="color: #F5F5DC; font-size: 1.1em; margin-top: 10px; font-style: italic;">深度解构不同圈子的“创作密码”</p>
    </div>
    """, unsafe_allow_html=True)

    st.header("🧪 深度关联：解构不同圈子的“创作密码”")
    st.write("为了回答“为什么同一拨影人能拍出截然不同的效果”，我们绘制词云，并通过关联规则挖掘两类电影在题材组合上的本质区别。")

    # 侧边栏设置：参数调整
    st.sidebar.subheader("关联规则参数设置")
    target_cluster = st.sidebar.selectbox("选择要分析的电影簇", options=[0, 2], format_func=lambda x: "冷门神作 (Cluster 0)" if x==0 else "大众经典 (Cluster 2)")
    min_support = st.sidebar.slider("最小支持度 (出现频率)", 0.01, 0.1, 0.02)
    min_lift = st.sidebar.slider("最小提升度 (相关性强度)", 1.2, 5.0, 2.0)

    # 2. 数据清洗与过滤（核心改进：去噪 + 同义词合并）
    synonym_map = {
        '动漫': '动画',
        '剧场版': '动画',
        '搞笑': '喜剧',
        '幽默': '喜剧',
        '同性': '同志',
        '惊悚': '恐怖',
        '戏曲': '戏剧',
        '日剧': '日本'
    }
    stop_tags = [
        # '美国', '中国', '日本', '法国', '英国', '德国', '韩国', '意大利', '台湾',
        '电影', '日本动画', '美国电影', '中国电影', '日本电影', '香港电影', '法国电影', '英国电影', '德国电影', '韩国电影', '意大利电影', '台湾电影','中国大陆','大陆'
    ]

    # ==========================================
    # 词云生成函数
    # ==========================================
    def generate_wordcloud(cluster_id, df, synonym_map, stop_tags):
        cluster_data = df[df['cluster_label'] == cluster_id].copy()
        all_tags = []
        for tags in cluster_data['tags']:
            if isinstance(tags, str):
                tag_list = [t.strip() for t in tags.split(',')]
            else:
                tag_list = tags
            clean_list = [synonym_map.get(t, t) for t in tag_list if t not in stop_tags]
            all_tags.extend(clean_list)
        text = " ".join(all_tags)
        wc = WordCloud(
            font_path='simhei.ttf',
            background_color='white',
            width=800,
            height=400,
            max_words=100,
            colormap='viridis' if cluster_id == 2 else 'magma'
        ).generate(text)
        return wc

    st.divider()
    st.subheader("🎨 主题画像：词云视觉对比")
    st.write("词云展示了不同圈子电影的“关键词”热度。")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("🌟 大众经典 (Cluster 2)")
        with st.spinner('生成中...'):
            wc2 = generate_wordcloud(2, movies_with_clusters, synonym_map, stop_tags)
            fig2, ax2 = plt.subplots()
            ax2.imshow(wc2, interpolation='bilinear')
            ax2.axis("off")
            st.pyplot(fig2)
        st.caption("大众经典：词汇多且泛化，涵盖了剧情、爱情、成长等几乎所有类型。是一种“横向扩张”的创作策略。")
    with col2:
        st.subheader("💎 冷门神作 (Cluster 0)")
        with st.spinner('生成中...'):
            wc0 = generate_wordcloud(0, movies_with_clusters, synonym_map, stop_tags)
            fig0, ax0 = plt.subplots()
            ax0.imshow(wc0, interpolation='bilinear')
            ax0.axis("off")
            st.pyplot(fig0)
        st.caption("冷门神作：词汇量相对少，但更突出。标签分布较垂直,如战争、犯罪、历史，是一种“纵向深挖”。同时，具有“时间沉淀性”（如1960s、1970s、黑白）。欧洲（意大利、法国）电影高口碑、低传阅度。")

    def clean_tags(tags):
        standardized_tags = [synonym_map.get(t, t) for t in tags]
        result = [t for t in standardized_tags if t not in stop_tags]
        return list(set(result))

    analysis_df = movies_with_clusters[movies_with_clusters['cluster_label'] == target_cluster].copy()
    analysis_df['filtered_tags'] = analysis_df['tags'].apply(clean_tags)

    mlb = MultiLabelBinarizer()
    tag_matrix = mlb.fit_transform(analysis_df['filtered_tags'])
    tag_df = pd.DataFrame(tag_matrix, columns=mlb.classes_)
    tag_df = tag_df.astype(bool)

    if not tag_df.empty:
        frequent_itemsets = apriori(tag_df, min_support=min_support, use_colnames=True)
        if not frequent_itemsets.empty:
            rules = association_rules(frequent_itemsets, metric="lift", min_threshold=min_lift)
            if not rules.empty:
                rules['combined'] = rules.apply(lambda x: frozenset(x['antecedents'] | x['consequents']), axis=1)
                rules = rules.drop_duplicates('combined').drop(columns=['combined'])
                top_rules = rules.sort_values('lift', ascending=False).head(10)
                st.divider()
                st.subheader(f"🎬 {'冷门神作' if target_cluster==0 else '大众经典'} 的核心题材关联")
                st.write(f"在过滤掉地理等冗余信息后，挖掘出该类电影特有的“成功配方”：")
                for i, row in top_rules.iterrows():
                    ant = list(row['antecedents'])
                    con = list(row['consequents'])
                    with st.expander(f"规则：{ant} ➜ {con}"):
                        c1, c2, c3 = st.columns(3)
                        c1.metric("提升度 (Lift)", f"{row['lift']:.2f}")
                        c2.metric("支持度", f"{row['support']:.2%}")
                        c3.metric("置信度", f"{row['confidence']:.2%}")
                        st.write("💡 **洞察：** 这说明当导演选择这几类题材结合时，作品更有可能被打上该类别的印记。")
            else:
                st.warning("提升度设定过高，未找到强关联规则。")
        else:
            st.warning("支持度设定过高，未找到频繁出现的标签组合。")
    else:
        st.error("数据处理出错，标签矩阵为空。")

    st.divider()
    st.info("""
    **数据洞察总结：**
    - **冷门神作**的规则较少，但提升度极高。说明冷门神作的创作模式是“垂直且极致”的。它们不追求面面俱到，而是在极小的垂直领域（如二战史实、邵氏武侠）做到了行业顶尖。
    - **大众经典**的规则虽多，但支持度和提升度普遍低。 这说明为了迎合最大公约数的观众，导演们更倾向于“广撒网”，结合多种类型而非深耕某一题材。
    """)


# -------------------------- 电影相似推荐页面 --------------------------
def movie_recommendation_page():
    """电影相似推荐页面"""
    # 使用紫色渐变设计
    st.markdown(f"""
    <div style="text-align: center; padding: 30px 0; background: linear-gradient(135deg, {MOVIE_THEME['深蓝']} 0%, {MOVIE_THEME['胶片紫']} 100%); 
                border-radius: 20px; margin-bottom: 30px; position: relative; box-shadow: 0 8px 16px rgba(0,0,0,0.2);">
        <div style="position: absolute; top: 0; left: 0; width: 100%; height: 5px; background: linear-gradient(90deg, #D4AF37, #6A5ACD); border-radius: 20px 20px 0 0;"></div>
        <h1 style="color: #D4AF37; font-family: 'Georgia', serif; font-size: 3em; margin: 0; 
                   text-shadow: 2px 2px 4px rgba(0,0,0,0.5);">📈 电影相似推荐系统</h1>
        <p style="color: #F5F5DC; font-size: 1.2em; margin-top: 10px; font-style: italic;">
            基于标签、类型、简介的智能推荐
        </p>
        <div style="position: absolute; bottom: -15px; left: 50%; transform: translateX(-50%); 
                    width: 200px; height: 3px; background: linear-gradient(90deg, #D4AF37, #6A5ACD); 
                    border-radius: 2px;"></div>
    </div>
    """, unsafe_allow_html=True)

    # ==========================================
    # 1. 数据准备与预处理
    # ==========================================
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import linear_kernel
    from ast import literal_eval

    @st.cache_data
    def load_and_prep_data():
        df = pd.read_csv('movies_with_clusters.csv')
        person = pd.read_csv('data/person.csv')
        relationships = pd.read_csv('data/relationships.csv')
        df['tags'] = df['tags'].fillna("[]").apply(literal_eval)
        df['tags'] = df['tags'].apply(lambda x: ', '.join(x))
        synonym_map = {'动漫': '动画', '剧场版': '动画', '搞笑': '喜剧', '幽默': '喜剧'}
        def create_soup(x):
            tags = [synonym_map.get(t, t) for t in x['tags'].split(', ')]
            genre = str(x['genre']).replace('/', ' ')
            return ' '.join(tags) + ' ' + genre + ' ' + str(x['summary'])[:50]
        df['soup'] = df.apply(create_soup, axis=1)
        df = df.reset_index(drop=True)
        return df

    movies = load_and_prep_data()

    # ==========================================
    # 2. 训练推荐模型 (TF-IDF)
    # ==========================================
    @st.cache_resource
    def compute_similarity_matrix(df):
        tfidf = TfidfVectorizer(stop_words=['电影', '美国', '中国'], min_df=3)
        tfidf_matrix = tfidf.fit_transform(df['soup'])
        cosine_sim = linear_kernel(tfidf_matrix, tfidf_matrix)
        return cosine_sim

    with st.spinner('正在启动推荐引擎...'):
        cosine_sim = compute_similarity_matrix(movies)

    indices = pd.Series(movies.index, index=movies['name']).drop_duplicates()

    # ==========================================
    # 3. 核心推荐函数
    # ==========================================
    def get_recommendations(title, cosine_sim=cosine_sim, filter_cluster=None):
        try:
            idx = indices[title]
            if isinstance(idx, pd.Series):
                idx = idx.iloc[0]
        except KeyError:
            return None
        sim_scores = list(enumerate(cosine_sim[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = sim_scores[1:31]
        movie_indices = [i[0] for i in sim_scores]
        result = movies.iloc[movie_indices].copy()
        result['similarity'] = [i[1] for i in sim_scores]
        if filter_cluster is not None:
            result = result[result['cluster_label'] == filter_cluster]
        return result.head(5)

    # ==========================================
    # 4. Streamlit 界面呈现
    # ==========================================
    st.divider()
    st.header("🔍 遗珠挖掘机：基于标签、类型、简介的相似推荐")

    col_search, col_mode = st.columns([3, 1])

    with col_search:
        selected_movie = st.selectbox(
            "请输入你喜欢的一部电影：",
            options=movies['name'].tolist(),
            index=int(movies[movies['name'] == '霸王别姬'].index[0]) if '霸王别姬' in movies['name'].values else 0
        )

    with col_mode:
        rec_mode = st.radio(
            "推荐模式",
            ("寻找同类", "挖掘冷门神作"),
            help="‘寻找同类’推荐相似度最高的电影；‘挖掘冷门神作’会专门从 Cluster 0 中寻找相似电影。"
        )

    target_cluster = 0 if rec_mode == "挖掘冷门神作" else None
    recommendations = get_recommendations(selected_movie, filter_cluster=target_cluster)

    if recommendations is not None and not recommendations.empty:
        st.subheader(f"如果你喜欢《{selected_movie}》，那你可能也会喜欢：")
        cols = st.columns(5)
        for i, (_, row) in enumerate(recommendations.iterrows()):
            with cols[i]:
                img_url = row['img'] if str(row['img']).startswith('http') else "https://via.placeholder.com/300x450?text=No+Image"
                st.markdown(
                    f"""
                    <div style="text-align: center;">
                        <img src=\"{img_url}\" style=\"width: 100%; border-radius: 5px; box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);\" referrerpolicy=\"no-referrer\">
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                st.markdown(f"**{row['name']}** ({row['year']})")
                cluster_name = "冷门神作" if row['cluster_label'] == 0 else ("大众经典" if row['cluster_label'] == 2 else "普通")
                st.caption(f"⭐ {row['rating']} |[{cluster_name}]")
                st.progress(min(row['similarity'], 1.0), text=f"相似度: {row['similarity']:.1%}")
                if isinstance(row['tags'], str):
                    tag_list = row['tags'].split(', ')
                    display_tags = ', '.join(tag_list[:3])
                else:
                    display_tags = ""
                st.markdown(f"<small style='color:gray'>标签: {display_tags}</small>", unsafe_allow_html=True)
    elif recommendations is None:
        st.error("未找到该电影信息。")
    else:
        st.warning("在目标类别中未找到足够相似的电影，尝试切换模式？")

# -------------------------- 主页面 --------------------------
def main():
    # 全局样式配置
    st.set_page_config(
        page_title="CineData Studio - 电影数据分析平台",
        page_icon="🎬",
        layout="wide",  # 使用wide布局以全屏显示
        initial_sidebar_state="expanded"
    )
    
    # 应用自定义CSS样式
    st.markdown(f"""
    <style>
    /* 全局样式 */
    .main {{
        background-color: {MOVIE_THEME['柔和米']};
        color: {MOVIE_THEME['深蓝']};
    }}
    
    /* 确保全屏宽度 */
    .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
        padding-left: 3rem;
        padding-right: 3rem;
        max-width: 100%;
    }}
    
    /* 侧边栏样式 */
    .css-1d391kg {{
        background-color: {MOVIE_THEME['影院蓝']};
    }}
    
    /* 按钮样式 */
    .stButton > button {{
        background: linear-gradient(90deg, {MOVIE_THEME['深蓝']}, {MOVIE_THEME['胶片紫']});
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: bold;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }}
    
    .stButton > button:hover {{
        background: linear-gradient(90deg, {MOVIE_THEME['胶片紫']}, {MOVIE_THEME['深蓝']});
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.2);
    }}
    
    /* 卡片阴影效果 */
    .stDataFrame, div[data-testid="stExpander"] {{
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        border-radius: 10px;
    }}
    
    /* 滑块样式 */
    .stSlider > div > div > div > div {{
        background: {MOVIE_THEME['胶片紫']} !important;
    }}
    
    .stSlider > div > div > div > div > div {{
        background: white !important;
        border: 3px solid {MOVIE_THEME['金色']} !important;
    }}
    
    /* 选择框样式 */
    .stSelectbox > div > div > div {{
        background-color: {MOVIE_THEME['银幕白']};
        border: 2px solid {MOVIE_THEME['影院蓝']};
        border-radius: 8px;
    }}
    
    /* 标题样式 */
    h1, h2, h3, h4 {{
        font-family: 'Georgia', 'Times New Roman', serif;
        font-weight: bold;
    }}
    
    /* 分隔线样式 */
    hr {{
        height: 3px;
        background: linear-gradient(90deg, {MOVIE_THEME['金色']}, {MOVIE_THEME['胶片紫']});
        border: none;
        margin: 20px 0;
    }}
    
    /* 成功/警告/信息框样式 */
    .stAlert {{
        border-radius: 10px;
        border-left: 5px solid {MOVIE_THEME['高亮青']};
    }}
    
    /* 进度条样式 */
    .stProgress > div > div > div > div {{
        background-color: {MOVIE_THEME['胶片紫']};
    }}
    
    /* 修复布局宽度问题 */
    .css-1v0mbdj {{
        max-width: 100%;
    }}
    
    /* 图表容器宽度 */
    .js-plotly-plot {{
        width: 100% !important;
    }}
    
    /* 添加电影胶片效果 */
    @keyframes filmStrip {{
        0% {{ transform: translateX(0); }}
        100% {{ transform: translateX(-50px); }}
    }}
    
    .film-strip {{
        position: relative;
        overflow: hidden;
        height: 5px;
        margin: 20px 0;
    }}
    
    .film-strip::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 200%;
        height: 100%;
        background: repeating-linear-gradient(
            90deg,
            {MOVIE_THEME['金色']},
            {MOVIE_THEME['金色']} 10px,
            {MOVIE_THEME['深蓝']} 10px,
            {MOVIE_THEME['深蓝']} 20px
        );
        animation: filmStrip 2s linear infinite;
    }}
    </style>
    """, unsafe_allow_html=True)
    
    # 初始化会话状态
    init_session_state()
    
    # 显示侧边栏菜单
    page = sidebar_menu()
    
    # 根据选择的页面显示相应内容
    if page == "🎭 数据清洗中心":
        data_cleaning_page()
    elif page == "📊 电影聚类":
        movie_clustering_page()
    elif page == "🔍 影人关联网":
        person_network_page()
    elif page == "📈 电影相似推荐":
        movie_recommendation_page()
    elif page == "☁️ 词云 & 关联规则":
        cloud_apriori_page()

if __name__ == "__main__":
    main()