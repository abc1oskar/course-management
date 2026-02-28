import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px

# --- 1. 初始化数据库 (修复：增加 finance_logs 初始化) ---
if 'db_v3' not in st.session_state:
    st.session_state.users = {
        "admin": {"pwd": "123", "role": "管理员", "name": "张校长", "is_active": True, "balance": 0, "total_recharged": 0},
        "director": {"pwd": "123", "role": "主任", "name": "李主任", "is_active": True, "balance": 0, "total_recharged": 0},
        "t1": {"pwd": "123", "role": "教师", "name": "王老师", "is_active": True, "balance": 0, "total_recharged": 0},
        "s1": {"pwd": "123", "role": "学生", "name": "周小明", "is_active": True, "balance": 10, "total_recharged": 20},
    }
    st.session_state.courses = {"C1": "艺术绘画", "C2": "少儿编程", "C3": "硬笔书法"}
    st.session_state.schedules = [
        {"date": datetime.now().date(), "time": "10:00", "course_id": "C1", "teacher_id": "t1", "student_id": "s1", "notes": "表现优异"}
    ]
    st.session_state.op_logs = []
    # --- 修复点：初始化财务日志 ---
    st.session_state.finance_logs = [
        {"日期": datetime.now().date(), "金额": 1000, "姓名": "系统初始化"}
    ]
    st.session_state.db_v3 = True

# --- 2. 通用辅助函数 ---
def add_log(action, details=""):
    log_entry = {
        "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "操作员": st.session_state.get("username", "系统"),
        "行为": action,
        "详情": details
    }
    st.session_state.op_logs.insert(0, log_entry)

def get_week_range(base_date):
    monday = base_date - timedelta(days=base_date.weekday())
    return [monday + timedelta(days=i) for i in range(7)]

# --- 3. 登录界面 ---
if 'logged_in' not in st.session_state:
    st.set_page_config(page_title="教务管理系统", layout="centered")
    st.title("🛡️ 智慧教务管理系统")
    with st.container(border=True):
        u = st.text_input("账号")
        p = st.text_input("密码", type="password")
        if st.button("登录系统", use_container_width=True):
            if u in st.session_state.users:
                user = st.session_state.users[u]
                if not user["is_active"]:
                    st.error("🚫 该账号已禁用归档，请联系管理员。")
                elif user["pwd"] == p:
                    st.session_state.logged_in = True
                    st.session_state.username = u
                    st.session_state.role = user["role"]
                    add_log("登录", "用户进入系统")
                    st.rerun()
                else:
                    st.error("密码错误")
            else:
                st.error("账号不存在")
    st.stop()

# --- 4. 侧边栏导航与全局设置 ---
st.set_page_config(page_title="教务系统", layout="wide")
role = st.session_state.role
user_name = st.session_state.users[st.session_state.username]['name']

with st.sidebar:
    st.title("🍎 导航菜单")
    st.write(f"当前用户: **{user_name}**")
    st.write(f"权限角色: `{role}`")
    st.divider()
    
    if 'view_date' not in st.session_state:
        st.session_state.view_date = datetime.now().date()
    
    st.subheader("📅 课表切换")
    c1, c2 = st.columns(2)
    if c1.button("⬅️ 上周"): st.session_state.view_date -= timedelta(days=7)
    if c2.button("下周 ➡️"): st.session_state.view_date += timedelta(days=7)
    if st.button("📅 回到本周", use_container_width=True): st.session_state.view_date = datetime.now().date()
    
    st.divider()
    menu_options = ["📅 智能课表", "📊 数据报表"]
    if role in ["管理员", "主任"]: menu_options += ["➕ 智能排课", "💰 课时资产"]
    if role == "管理员": menu_options += ["👥 用户管理"]
    menu_options += ["📜 操作日志"]
    
    choice = st.radio("功能选择", menu_options)
    
    if st.button("🚪 退出登录", use_container_width=True):
        add_log("登出", "用户退出系统")
        st.session_state.clear()
        st.rerun()

# --- 5. 功能模块实现 ---

# A. 智能课表
if choice == "📅 智能课表":
    current_week = get_week_range(st.session_state.view_date)
    st.header(f"📅 周课表 ({current_week[0]} ~ {current_week[-1]})")
    
    times = [f"{h:02d}:00" for h in range(9, 22)]
    days_labels = [f"{d.strftime('%m-%d')} ({['一','二','三','四','五','六','日'][d.weekday()]})" for d in current_week]
    
    df_grid = pd.DataFrame("", index=times, columns=days_labels)
    
    for item in st.session_state.schedules:
        if item['date'] in current_week:
            if role == "学生" and item['student_id'] != st.session_state.username:
                continue
            d_idx = current_week.index(item['date'])
            col = days_labels[d_idx]
            c_name = st.session_state.courses.get(item['course_id'], "未知")
            t_name = st.session_state.users[item['teacher_id']]['name']
            s_name = st.session_state.users[item['student_id']]['name']
            cell_content = f"{c_name}\n👩‍🏫{t_name}\n👶{s_name}"
            df_grid.at[item['time'], col] = cell_content

    st.table(df_grid)
    
    with st.expander("📝 课程详情与教学反馈"):
        for i, sch in enumerate(st.session_state.schedules):
            if sch['date'] in current_week:
                if role == "学生" and sch['student_id'] != st.session_state.username: continue
                st.write(f"**{sch['date']} {sch['time']}** | {st.session_state.courses[sch['course_id']]} | 学生: {st.session_state.users[sch['student_id']]['name']}")
                if role in ["管理员", "教师"] and (sch['teacher_id'] == st.session_state.username or role == "管理员"):
                    new_note = st.text_input("编辑备注", value=sch.get('notes',''), key=f"note_{i}")
                    if st.button("更新备注", key=f"btn_{i}"):
                        sch['notes'] = new_note
                        add_log("更新备注", f"修改了课程 {sch['date']} 的笔记")
                        st.success("更新成功")
                else:
                    st.info(f"教师反馈: {sch.get('notes', '暂无反馈')}")

# B. 数据报表 (修复：增加数据存在性检查，防止图表崩溃)
elif choice == "📊 数据报表":
    st.header("📊 校区运营数据看板")
    
    m1, m2, m3, m4 = st.columns(4)
    active_stu = [k for k,v in st.session_state.users.items() if v['role']=='学生' and v['is_active']]
    m1.metric("在读学员", len(active_stu))
    m2.metric("总排课量", len(st.session_state.schedules))
    m3.metric("待消耗课时", sum(st.session_state.users[k]['balance'] for k in active_stu))
    m4.metric("本周排课", len([s for s in st.session_state.schedules if s['date'] in get_week_range(datetime.now().date())]))

    tab1, tab2, tab3, tab4 = st.tabs(["学员与财务", "教师绩效", "排课分布", "预警名单"])

    with tab1:
        st.subheader("💰 资产与财务分析")
        col_a, col_b = st.columns(2)
        
        # 财务趋势修复：检查 finance_logs 是否有数据
        if st.session_state.finance_logs:
            df_fin = pd.DataFrame(st.session_state.finance_logs)
            df_fin["日期"] = pd.to_datetime(df_fin["日期"])
            df_fin = df_fin.sort_values("日期")
            fig_fin = px.line(df_fin, x="日期", y="金额", title="现金流收入趋势", markers=True)
            col_a.plotly_chart(fig_fin, use_container_width=True)
        else:
            col_a.info("暂无现金流收入数据")
        
        # 充值 vs 余额修复：检查是否有学员数据
        if active_stu:
            stu_stats = []
            for k in active_stu:
                u = st.session_state.users[k]
                stu_stats.append({"姓名": u['name'], "可用余额": u['balance'], "累计充值": u['total_recharged']})
            df_stu = pd.DataFrame(stu_stats)
            fig_stu = px.bar(df_stu, x="姓名", y=["可用余额", "累计充值"], barmode="group", title="学员资产对比")
            col_b.plotly_chart(fig_stu, use_container_width=True)
        else:
            col_b.info("暂无学员资产数据")

    with tab2:
        st.subheader("👩‍🏫 教师授课工作量分析")
        t_counts = {}
        for s in st.session_state.schedules:
            name = st.session_state.users[s['teacher_id']]['name']
            t_counts[name] = t_counts.get(name, 0) + 1
        
        if t_counts:
            df_t = pd.DataFrame(list(t_counts.items()), columns=["老师", "总课时数"])
            fig_pie = px.pie(df_t, values="总课时数", names="老师", hole=0.4, title="教师授课占比")
            st.plotly_chart(fig_pie)
            st.dataframe(df_t.sort_values("总课时数", ascending=False), use_container_width=True)
        else:
            st.info("暂无排课记录")

    with tab3:
        st.subheader("🔥 排课密度热力图 (9:00 - 21:00)")
        heatmap_data = pd.DataFrame(0, index=[f"{h:02d}:00" for h in range(9, 22)], 
                                    columns=["周一", "周二", "周三", "周四", "周五", "周六", "周日"])
        day_map = {0:"周一", 1:"周二", 2:"周三", 3:"周四", 4:"周五", 5:"周六", 6:"周日"}
        
        for s in st.session_state.schedules:
            weekday = day_map[s['date'].weekday()]
            if s['time'] in heatmap_data.index:
                heatmap_data.at[s['time'], weekday] += 1
        
        fig_heat = px.imshow(heatmap_data, text_auto=True, color_continuous_scale='YlOrRd',
                            labels=dict(x="星期", y="时间段", color="课节数"),
                            title="全校排课密集度分析")
        st.plotly_chart(fig_heat, use_container_width=True)

    with tab4:
        st.subheader("⚠️ 课时不足学员预警 (低于3节)")
        # 修复：获取最新的学员统计
        stu_stats_current = [{"姓名": st.session_state.users[k]['name'], "可用余额": st.session_state.users[k]['balance']} for k in active_stu]
        low_balance = [s for s in stu_stats_current if s['可用余额'] < 3]
        if low_balance:
            st.warning("以下学员课时即将耗尽，请及时联系续费：")
            st.table(pd.DataFrame(low_balance))
        else:
            st.success("目前所有学员课时充足。")

# C. 用户管理
elif choice == "👥 用户管理":
    st.header("👥 用户权限与档案管理")
    tab_active, tab_archived, tab_add = st.tabs(["✅ 活跃用户", "📁 已归档账号", "➕ 添加新用户"])
    with tab_active:
        for uid, info in list(st.session_state.users.items()):
            if info['is_active']:
                c1, c2, c3, c4 = st.columns([1,1,1,1])
                c1.write(f"**{info['name']}** ({uid})")
                c2.write(f"角色: {info['role']}")
                if c3.button("禁用归档", key=f"dis_{uid}"):
                    st.session_state.users[uid]['is_active'] = False
                    add_log("归档用户", f"禁用了账号 {uid}")
                    st.rerun()
                if c4.button("重置密码", key=f"reset_{uid}"):
                    st.session_state.users[uid]['pwd'] = "123"
                    st.toast(f"{uid} 密码已重置为 123")
    with tab_archived:
        archived_users = {k: v for k, v in st.session_state.users.items() if not v['is_active']}
        if not archived_users: st.write("暂无归档账号")
        else:
            for uid, info in archived_users.items():
                c1, c2, c3 = st.columns([2,1,1])
                c1.write(f"🚫 {info['name']} ({uid}) - {info['role']}")
                if c2.button("恢复账号", key=f"re_{uid}"):
                    st.session_state.users[uid]['is_active'] = True
                    add_log("恢复用户", f"激活了账号 {uid}")
                    st.rerun()
                if c3.button("彻底删除", key=f"del_{uid}"):
                    del st.session_state.users[uid]
                    st.rerun()
    with tab_add:
        with st.form("new_user_form", clear_on_submit=True):
            st.subheader("创建新账号")
            new_uid = st.text_input("登录账号 (ID)")
            new_pwd = st.text_input("初始密码", value="123")
            new_name = st.text_input("真实姓名")
            new_role = st.selectbox("分配角色", ["管理员", "主任", "教师", "学生"])
            if st.form_submit_button("确认添加用户"):
                if new_uid in st.session_state.users: st.error("账号 ID 已存在！")
                elif not new_uid or not new_name: st.error("请完整填写信息")
                else:
                    st.session_state.users[new_uid] = {"pwd": new_pwd, "role": new_role, "name": new_name, "is_active": True, "balance": 0, "total_recharged": 0}
                    add_log("新增用户", f"创建了 {new_role}:{new_name}")
                    st.success(f"用户 {new_name} 创建成功！")

# D. 智能排课
elif choice == "➕ 智能排课":
    st.header("⚙️ 批量排课引擎")
    with st.form("schedule_form"):
        col1, col2, col3 = st.columns(3)
        d = col1.date_input("首课日期")
        t = col2.selectbox("上课时间", [f"{h:02d}:00" for h in range(9, 22)])
        mode = col3.radio("频率", ["单次", "每周循环(8周)"])
        c_id = st.selectbox("课程名称", list(st.session_state.courses.keys()), format_func=lambda x: st.session_state.courses[x])
        t_id = st.selectbox("授课教师", [k for k,v in st.session_state.users.items() if v['role']=='教师'], format_func=lambda x: st.session_state.users[x]['name'])
        s_id = st.selectbox("选择学生", [k for k,v in st.session_state.users.items() if v['role']=='学生'], format_func=lambda x: st.session_state.users[x]['name'])
        if st.form_submit_button("发布课程"):
            num = 8 if mode == "每周循环(8周)" else 1
            for i in range(num):
                new_d = d + timedelta(weeks=i)
                st.session_state.schedules.append({"date": new_d, "time": t, "course_id": c_id, "teacher_id": t_id, "student_id": s_id, "notes": ""})
            add_log("排课操作", f"安排了 {st.session_state.courses[c_id]} ({mode})")
            st.success("排课成功！请前往智能课表查看。")

# E. 课时资产 (修复：充值时同步记录到 finance_logs)
elif choice == "💰 课时资产":
    st.header("💰 账户余额管理")
    students_data = [
        {"账号": k, "姓名": v['name'], "可用余额": v['balance'], "累计充值": v['total_recharged']}
        for k, v in st.session_state.users.items() if v['role'] == "学生" and v['is_active']
    ]
    st.dataframe(pd.DataFrame(students_data), use_container_width=True)
    
    with st.expander("💳 快速充值"):
        target = st.selectbox("选择学生", [d["账号"] for d in students_data])
        amount = st.number_input("充值数量", min_value=1, value=10)
        price_val = st.number_input("实收金额 (元)", min_value=0, value=1000) # 模拟真实金额
        if st.button("确认充值"):
            st.session_state.users[target]['balance'] += amount
            st.session_state.users[target]['total_recharged'] += amount
            
            # --- 修复点：记录流水供报表展示 ---
            st.session_state.finance_logs.append({
                "日期": datetime.now().date(),
                "金额": price_val,
                "姓名": st.session_state.users[target]['name']
            })
            
            add_log("充值", f"为 {target} 充值 {amount} 课时")
            st.success("充值成功")
            st.rerun()

# F. 操作日志
elif choice == "📜 操作日志":
    st.header("📜 系统审计日志")
    if not st.session_state.op_logs: st.write("暂无操作记录")
    else: st.dataframe(pd.DataFrame(st.session_state.op_logs), use_container_width=True, height=600)
