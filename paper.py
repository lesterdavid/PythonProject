from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH


def set_chinese_font(run, font_name='Microsoft YaHei'):
    """
    强制设置一段文本的中文字体
    """
    run.font.name = font_name
    # 这一步是关键：设置xml中的eastAsia字体
    r = run._element
    r.rPr.rFonts.set(qn('w:eastAsia'), font_name)


def create_v2x_review_docx_fixed():
    doc = Document()

    # --- 全局样式设置 (可选，防止正文乱码) ---
    style = doc.styles['Normal']
    style.font.name = 'Microsoft YaHei'
    style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
    style.font.size = Pt(11)

    # --- 标题 ---
    head = doc.add_heading('', level=0)
    run = head.add_run('5G车联网 (V2X) 关键技术演进与AI赋能综述报告')
    set_chinese_font(run, 'Microsoft YaHei')
    head.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 副标题
    p = doc.add_paragraph()
    run = p.add_run('时间范围：2023-2025 | 关键词：5G NR-V2X, DRL, URLLC, ISAC')
    set_chinese_font(run)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph('')

    # --- 1. 摘要 ---
    doc.add_heading('1. 摘要 (Abstract)', level=1)
    abstract_text = (
        "本报告调研了5G NR-V2X（New Radio Vehicle-to-Everything）领域的近期研究进展。面对车联网高移动性、"
        "网络拓扑动态变化及超低延迟（URLLC）的严苛要求，学术界的研究重心正从传统的“规则驱动”向“数据驱动（AI/ML）”转变。"
        "本综述选取了5篇代表性论文，重点分析了深度强化学习（DRL）和联邦学习（FL）在解决侧行链路（Sidelink）资源冲突、"
        "通感一体化（JCS）、多播URLLC及毫米波波束追踪等问题上的应用。分析表明，未来的V2X网络将更加注重信息新鲜度（AoI）与隐私保护的平衡。"
    )
    run = doc.add_paragraph().add_run(abstract_text)
    set_chinese_font(run)

    # --- 2. 核心文献列表 ---
    doc.add_heading('2. 核心文献列表 (Selected Bibliography)', level=1)
    papers = [
        "[Paper 1 - 通感一体化] Reinforcement Learning-Based Resource Allocation Scheme of NR-V2X Sidelink for Joint Communication and Sensing (MDPI Sensors, 2025)",
        "[Paper 2 - 灵活参数集] RLFN-VRA: Reinforcement Learning-based Flexible Numerology V2V Resource Allocation for 5G NR V2X Networks (IEEE Trans. Intell. Vehicles, 2024)",
        "[Paper 3 - 联邦学习/多播] Enhancing 5G V2X URLLC Broadcast/Multicast Services With FL-Based Wireless Resource Allocation (ResearchGate, 2025)",
        "[Paper 4 - AoI/能耗] Joint Optimization of Age of Information and Energy Consumption in NR-V2X System Based on DRL (MDPI Sensors, 2024)",
        "[Paper 5 - 毫米波波束] Deep Reinforcement Learning Assisted Beam Tracking and Data Transmission for 5G V2X Networks (PMC, 2023)"
    ]
    for p_text in papers:
        p = doc.add_paragraph(style='List Bullet')
        run = p.add_run(p_text)
        set_chinese_font(run)

    # --- 3. 核心内容分析 ---
    doc.add_heading('3. 核心内容分析 (Critical Analysis)', level=1)

    doc.add_heading('3.1 单篇论文深度解析', level=2)

    # 辅助函数：快速添加带加粗的段落
    def add_paper_section(title, core_idea, problem, outcome=None):
        p = doc.add_paragraph()

        r1 = p.add_run(title + '\n')
        r1.bold = True
        set_chinese_font(r1)

        r2 = p.add_run('核心思想：')
        r2.bold = True
        set_chinese_font(r2)

        r3 = p.add_run(f' {core_idea}\n')
        set_chinese_font(r3)

        if outcome:
            r4 = p.add_run('主要结论：')
        else:
            r4 = p.add_run('解决问题：')
        r4.bold = True
        set_chinese_font(r4)

        r5 = p.add_run(f' {problem if not outcome else outcome}')
        set_chinese_font(r5)

    add_paper_section(
        'Paper 1: 通感一体化 (JCS) 与资源冲突',
        '提出了一种 CCM-SPS 方案，结合Q-learning（强化学习）来优化SPS参数。',
        '将“连续碰撞检测”机制引入全双工系统，利用RL动态调整资源预留周期，解决了感知与通信的资源争夺问题。'
    )

    doc.add_paragraph('')

    add_paper_section(
        'Paper 2: 灵活参数集 (Flexible Numerology)',
        '提出了 RLFN-VRA 算法。利用5G NR的灵活物理层参数，通过DRL智能体动态选择最佳的子载波间隔。',
        '',
        outcome='相比传统固定参数方法，消息丢失率降低了至少5%。'
    )

    doc.add_paragraph('')

    add_paper_section(
        'Paper 3: 联邦学习 (FL) 赋能多播URLLC',
        '结合联邦学习和多智能体强化学习。车辆在本地训练模型，仅上传梯度参数到基站进行聚合。',
        '',
        outcome='在保护隐私的同时，显著提升了URLLC业务的可靠性，特别适用于密集车流场景。'
    )

    doc.add_paragraph('')

    add_paper_section(
        'Paper 4: 信息年龄 (AoI) 优化',
        '构建了一个联合优化问题，目标是最小化系统平均AoI和能耗，采用了基于 DQN 的算法。',
        '',
        outcome='证明了在NR-V2X中，优化AoI比单纯优化吞吐量更能提升自动驾驶的安全性。'
    )

    doc.add_paragraph('')

    add_paper_section(
        'Paper 5: 毫米波波束追踪 (Beam Tracking)',
        '提出了基于 TD3 (Twin Delayed DDPG) 的波束追踪算法。利用历史信道状态信息，预测车辆位置和最佳波束方向。',
        '',
        outcome='引入LSTM/RNN层处理时序相关性，使得在高移动性场景下的波束追踪准确率大幅提升。'
    )

    doc.add_heading('3.2 横向对比分析 (Comparative Synthesis)', level=2)
    p_desc = doc.add_paragraph()
    run = p_desc.add_run("下表从优化目标、核心技术及适用场景三个维度对这5篇论文进行了对比：")
    set_chinese_font(run)

    # --- 表格生成 ---
    table = doc.add_table(rows=1, cols=6)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    headers = ["维度", "Paper 1 (JCS-RL)", "Paper 2 (RLFN)", "Paper 3 (FL-URLLC)", "Paper 4 (AoI-DRL)",
               "Paper 5 (Beam)"]

    for i, h in enumerate(headers):
        run = hdr_cells[i].paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(9)
        set_chinese_font(run)

    # 数据行
    data = [
        ["主要痛点", "通信与感知干扰", "业务QoS差异", "隐私与多播效率", "数据新鲜度(AoI)", "高速移动连接中断"],
        ["AI/算法", "Q-Learning", "DRL", "Federated Learning", "DQN", "TD3"],
        ["物理层", "全双工", "灵活参数集", "多播", "功率/RRI控制", "毫米波 (mmWave)"],
        ["架构", "分布式", "分布式", "端-边协同", "混合", "协同"],
        ["关键指标", "感知精度/碰撞率", "丢包率/延迟", "隐私/可靠性", "AoI", "频谱效率/精度"]
    ]

    for row_data in data:
        row_cells = table.add_row().cells
        for i, item in enumerate(row_data):
            run = row_cells[i].paragraphs[0].add_run(item)
            run.font.size = Pt(9)
            set_chinese_font(run)

    doc.add_paragraph('')  # 空行

    p_summ_title = doc.add_paragraph()
    run = p_summ_title.add_run("归纳总结：")
    run.bold = True
    set_chinese_font(run)

    summary_bullets = [
        "演进趋势：研究重心从单一吞吐量向AoI（信息新鲜度）和感知-通信权衡转变。",
        "AI模型选择：无通用最优解。毫米波偏向复杂深度网络(TD3)，端侧资源分配偏向轻量级RL。",
        "隐私计算：联邦学习(FL)的引入标志着“数据不出车”将成为V2X分布式训练的主流架构。"
    ]
    for b in summary_bullets:
        p = doc.add_paragraph(style='List Bullet')
        run = p.add_run(b)
        set_chinese_font(run)

    # --- 4. 挑战与未来方向 ---
    doc.add_heading('4. 挑战与未来方向 (Future Directions)', level=1)
    future_bullets = [
        "高移动性下的泛化能力：需引入元学习(Meta-Learning)解决仿真与现实的Gap。",
        "通感一体化波形设计：需研发专门针对V2X的ISAC融合波形。",
        "去中心化信任机制：结合区块链技术防止恶意车辆上传虚假梯度参数。"
    ]
    for b in future_bullets:
        p = doc.add_paragraph(style='List Bullet')
        run = p.add_run(b)
        set_chinese_font(run)

    # --- 保存文件 ---
    filename = '5G_V2X_Survey_Report_Fixed.docx'
    doc.save(filename)
    print(f"修复版文档已成功生成：{filename}")


if __name__ == "__main__":
    create_v2x_review_docx_fixed()