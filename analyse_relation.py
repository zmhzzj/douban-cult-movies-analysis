import pandas as pd
import networkx as nx
import streamlit as st
import plotly.graph_objects as go

# 设置页面布局为宽屏
st.set_page_config(layout="wide")

# 1. 加载数据
@st.cache_data
def load_data():
    # 注意：请确保路径正确，如果文件在当前目录则去掉 'data/'
    relationships = pd.read_csv('data/relationships.csv')
    movies_with_clusters = pd.read_csv('movies_with_clusters.csv')
    person = pd.read_csv('data/person.csv')
    return relationships, movies_with_clusters, person

relationships, movies_with_clusters, person = load_data()

st.title("🎬 影坛对比：冷门神作 vs. 大众经典 影人网络")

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

# ================= 新增：剔除孤立点 =================
# 找到所有没有任何连线的节点并移除
isolates = list(nx.isolates(G))
G.remove_nodes_from(isolates)
# =================================================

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
            return '#F39C12', '大众经典圈' 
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
    
    # 修改后的节点绘制：去掉 +text，仅保留 markers
    fig.add_trace(go.Scatter(
        x=node_x, 
        y=node_y, 
        mode='markers', 
        hoverinfo='text',
        marker=dict(
            size=[centrality[n]*120 + 12 for n in G.nodes()], 
            color=node_color, 
            line_width=1.5,
            line=dict(color='white') # 给节点加个白圈边框，看起来更清晰
        ),
        hovertext=node_text  # 鼠标悬停时显示的文字
    ))

    fig.update_layout(
        showlegend=False, 
        height=750, 
        template="plotly_dark",
        margin=dict(b=0, l=0, r=0, t=40),
        # 移除坐标轴线以美化界面
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        # 优化悬停标签的外观
        hoverlabel=dict(
            bgcolor="black",
            font_size=13,
            font_family="Rockwell"
        )
    )

    # 7. 布局展示
    col1, col2 = st.columns([3, 1])

    with col1:
        st.plotly_chart(fig, width='stretch')
        st.info("💡 颜色说明：🟣 紫色 = 冷门神作核心； 🟠 橙色 = 大众经典核心； 🟡 金色 = 跨界全才")

    with col2:
        st.subheader("👤 人物详情档案")
        # 让用户搜索
        search_list = ["请选择"] + [name_map.get(n, n) for n in G.nodes()]
        selected_name = st.selectbox("搜索网络中的影人：", sorted(search_list))
        
        if selected_name != "请选择":
            # 反查ID
            rev_name_map = {v: k for k, v in name_map.items() if v in [name_map.get(n) for n in G.nodes()]}
            sid = rev_name_map.get(selected_name)
            
            if sid:
                p_info = person[person['id'] == sid].iloc[0]
                if str(p_info['img']) != 'nan':
                    st.image(p_info['img'], width=150)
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