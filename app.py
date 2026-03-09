import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os

# 1. 页面基本设置（贴合你的莫兰迪高级审美）
st.set_page_config(page_title="大五人格：探索真实与理想", layout="centered")
st.title("🌟 大五人格：绘制你的专属形状")
st.markdown("请根据你的第一直觉作答。我们将探索你的**真实自我**，以及你心目中的**理想自我**。")

# 2. 题目设定
questions = [
    "1. 是保守的",
    "2. 大部分人是可信的",
    "3. 做事懒惰",
    "4. 是放松的，能比较好地应对压力",
    "5. 很少有艺术方面的爱好",
    "6. 喜欢社交和娱乐聚会",
    "7. 容易发现别人的错误",
    "8. 一旦确立目标，就会坚持完成",
    "9. 容易紧张",
    "10. 头脑中会有生动的画面想象"
]
options = ["1: 非常不符合", "2: 不符合", "3: 中立", "4: 符合", "5: 非常符合"]

# 本地简单数据库（CSV文件）用于存储全班数据
DATA_FILE = "class_data.csv"

# 计算得分的函数
def calculate_ocean(scores):
    # 提取数字 (例如从 "4: 符合" 提取 4)
    s = [int(str(x)[0]) for x in scores]
    
    # 计分公式：正向题直接加，反向题用 (6 - 得分)
    # 反向题：1, 3, 4, 5, 7
    E = s[5] + (6 - s[0])
    A = s[1] + (6 - s[6])
    C = s[7] + (6 - s[2])
    N = s[8] + (6 - s[3])
    O = s[9] + (6 - s[4])
    return [E, O, A, C, N] # 按照 E, O, A, C, N 的顺序排列，为了画图美观

# 3. 问卷表单
if "submitted" not in st.session_state:
    st.session_state.submitted = False

if not st.session_state.submitted:
    with st.form("ocean_form"):
        st.subheader("第一部分：真实的你")
        st.markdown("以下描述在多大程度上反映了**真实的你**？")
        real_scores = []
        for q in questions:
            ans = st.radio(q, options, index=2, horizontal=True, key=f"real_{q}")
            real_scores.append(ans)
            
        st.divider()
        
        st.subheader("第二部分：理想的你")
        st.markdown("如果可以自由选择，你**希望（理想中）**自己是什么样子的？")
        ideal_scores = []
        for q in questions:
            ans = st.radio(q, options, index=2, horizontal=True, key=f"ideal_{q}")
            ideal_scores.append(ans)
            
        submit_btn = st.form_submit_button("✨ 提交并生成我的性格雷达")
        
        if submit_btn:
            # 计算得分
            real_ocean = calculate_ocean(real_scores)
            ideal_ocean = calculate_ocean(ideal_scores)
            
            # 存储到CSV，用于计算全班平均分
            new_data = pd.DataFrame([{
                "R_E": real_ocean[0], "R_O": real_ocean[1], "R_A": real_ocean[2], "R_C": real_ocean[3], "R_N": real_ocean[4],
                "I_E": ideal_ocean[0], "I_O": ideal_ocean[1], "I_A": ideal_ocean[2], "I_C": ideal_ocean[3], "I_N": ideal_ocean[4]
            }])
            
            if not os.path.exists(DATA_FILE):
                new_data.to_csv(DATA_FILE, index=False)
            else:
                new_data.to_csv(DATA_FILE, mode='a', header=False, index=False)
                
            # 保存到当前用户的状态中
            st.session_state.real_ocean = real_ocean
            st.session_state.ideal_ocean = ideal_ocean
            st.session_state.submitted = True
            st.rerun()

# 4. 结果展示页面
else:
    st.success("提交成功！往下看你的专属图谱。")
    st.markdown("---")
    
    # 读取全班数据计算平均分
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        class_real_avg = df[['R_E', 'R_O', 'R_A', 'R_C', 'R_N']].mean().tolist()
        class_ideal_avg = df[['I_E', 'I_O', 'I_A', 'I_C', 'I_N']].mean().tolist()
    else:
        class_real_avg = st.session_state.real_ocean
        class_ideal_avg = st.session_state.ideal_ocean
        
    categories = ['外倾性 (E)', '开放性 (O)', '宜人性 (A)', '尽责性 (C)', '神经质 (N)']
    
    # 为了让雷达图闭合，需要把第一个数据加到最后
    def close_line(data):
        return data + [data[0]]
    categories_closed = close_line(categories)

    # 图1：真实自我 vs 全班真实平均
    st.subheader("🔍 图1：真实的你 vs. 课堂均分 (常模)")
    fig1 = go.Figure()
    fig1.add_trace(go.Scatterpolar(
        r=close_line(st.session_state.real_ocean), theta=categories_closed, fill='toself',
        name='真实的你', line_color='#7B8B9A' # 雾霾蓝
    ))
    fig1.add_trace(go.Scatterpolar(
        r=close_line(class_real_avg), theta=categories_closed, fill='none',
        name='全班真实均分', line_color='#A9A9A9', line_dash='dash' # 灰色虚线
    ))
    fig1.update_layout(polar=dict(radialaxis=dict(visible=True, range=[2, 10])), showlegend=True)
    st.plotly_chart(fig1, use_container_width=True)
    
    st.markdown("---")
    
    # 图2：理想自我 vs 全班理想平均
    st.subheader("✨ 图2：理想的你 vs. 全班理想均分")
    st.markdown("注意观察左上角**神经质(N)**那个维度的‘凹陷’，想想这是为什么？")
    fig2 = go.Figure()
    fig2.add_trace(go.Scatterpolar(
        r=close_line(st.session_state.ideal_ocean), theta=categories_closed, fill='toself',
        name='理想的你', line_color='#C47A6A' # 豆沙红
    ))
    fig2.add_trace(go.Scatterpolar(
        r=close_line(class_ideal_avg), theta=categories_closed, fill='none',
        name='全班理想均分', line_color='#A9A9A9', line_dash='dash'
    ))
    fig2.update_layout(polar=dict(radialaxis=dict(visible=True, range=[2, 10])), showlegend=True)
    st.plotly_chart(fig2, use_container_width=True)

    if st.button("重新测试"):
        st.session_state.submitted = False
        st.rerun()