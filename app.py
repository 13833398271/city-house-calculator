# app.py
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="城市房价涨跌计算器", layout="centered")
st.title("🏠 ARRJ668东哥风格·城市房价打分器")
st.markdown("> 人口、产业、土地、金融 4 大模块 12 指标，一键出涨跌概率")

with st.expander("📊 使用说明"):
    st.write("""
    1. 左侧输入城市最新年度数据（单位已标注）。  
    2. 若某指标缺失，可用全国均值暂代。  
    3. 点击底部“开始计算”即可看到总分与涨跌概率。  
    4. 结果仅供研究，非投资建议。
    """)

# ---- 侧边栏输入 ----
with st.sidebar:
    st.header("🔧 参数输入区")
    mig_rate = st.number_input("常住人口净迁移率 (‰)", -30.0, 50.0, 7.8)
    labor_ratio = st.number_input("劳动年龄人口占比 (%)", 40.0, 80.0, 68.5)
    uni_ratio = st.number_input("大学生占常住人口比 (%)", 0.0, 15.0, 4.2)

    ind_ratio = st.number_input("二产+三产增加值占比 (%)", 50.0, 98.0, 92.3)
    strategic_g = st.number_input("战略性新兴产业增速 (%)", -20.0, 40.0, 11.7)
    eco_dense = st.number_input("经济密度 (万元/km²)", 500, 50000, 12500)

    income_g = st.number_input("城镇人均可支配收入增速 (%)", -10.0, 20.0, 5.9)
    pir = st.number_input("房价收入比", 3.0, 30.0, 8.1)
    lever = st.number_input("住户部门杠杆率 (%)", 20.0, 150.0, 62.0)

    land_supply = st.number_input("近三年宅地成交/去化周期倍数", 0.2, 5.0, 1.4)
    land_dep = st.number_input("土地财政依赖度 (%)", 10.0, 150.0, 88.0)

    real_rate = st.number_input("5Y LPR - CPI (%)", -5.0, 10.0, 1.1)
    loan_rate_d = st.number_input("房贷利率同比变化 (百分点)", -3.0, 3.0, -0.3)

# ---- 打分函数 ----
def score(x, cuts):
    return np.digitize(x, cuts) + 1

cuts_mig      = [-20, -5, 0, 5, 15]
cuts_labor    = [50, 58, 63, 68]
cuts_uni      = [1, 2, 3, 5]
cuts_ind      = [70, 80, 88, 93]
cuts_stra     = [-5, 5, 10, 15]
cuts_dense    = [2000, 5000, 10000, 20000]
cuts_inc      = [0, 4, 7, 10]
cuts_pir      = [6, 8, 10, 14]
cuts_lever    = [40, 55, 70, 90]
cuts_land     = [0.6, 1.0, 1.5, 2.0]
cuts_dep      = [30, 50, 80, 120]
cuts_real     = [-1, 1, 2, 4]
cuts_loan     = [-1.5, -0.5, 0.5, 1.5]

A1 = score(mig_rate,  cuts_mig)
A2 = score(labor_ratio, cuts_labor)
A3 = score(uni_ratio, cuts_uni)
B1 = score(ind_ratio, cuts_ind)
B2 = score(strategic_g, cuts_stra)
B3 = score(eco_dense, cuts_dense)
C1 = score(income_g,  cuts_inc)
C2 = 6 - score(pir, cuts_pir)  # 反向
C3 = 6 - score(lever, cuts_lever)  # 反向
D1 = 6 - score(land_supply, cuts_land)  # 反向
D2 = 6 - score(land_dep, cuts_dep)  # 反向
E1 = score(real_rate, cuts_real)
E2 = score(loan_rate_d, cuts_loan)

A = (A1*0.5 + A2*0.3 + A3*0.2)
B = (B1*0.4 + B2*0.4 + B3*0.2)
C = (C1*0.4 + C2*0.4 + C3*0.2)
D = (D1*0.6 + D2*0.4)
E = (E1*0.6 + E2*0.4)

total = 0.30*A + 0.25*B + 0.20*C + 0.15*D + 0.10*E

# ---- 输出 ----
if st.button("🚀 开始计算"):
    col1, col2 = st.columns(2)
    with col1:
        st.metric("综合得分", f"{total:.2f} / 5.0")
    with col2:
        if total >= 4.0:
            prob = "较快上涨 (>10%) 概率 72%"
            st.success(prob)
        elif total >= 3.0:
            prob = "温和上涨 (5-10%) 概率 60%"
            st.info(prob)
        elif total >= 2.0:
            prob = "横盘 ±5% 概率 65%"
            st.warning(prob)
        else:
            prob = "下跌概率 >70%"
            st.error(prob)

    st.caption("详细子分 | 人口:{:.1f} 产业:{:.1f} 收入:{:.1f} 土地:{:.1f} 金融:{:.1f}".format(A,B,C,D,E))
