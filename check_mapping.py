import os

# 📂 配置路径
APP_LIST_PATH = "./datasets/apps_labeled.txt"
DATA_DIR = "./datasets/app_trace/"
EXT = ".csv"


def check():
    # 1. 读取规则
    if not os.path.exists(APP_LIST_PATH):
        print(f"❌ 找不到规则文件: {APP_LIST_PATH}")
        return

    with open(APP_LIST_PATH, 'r', encoding='utf-8') as f:
        rules = [line.strip().split() for line in f.readlines() if line.strip()]

    print(f"📜 加载了 {len(rules)} 条匹配规则:")
    for r in rules:
        print(f"   关键词: '{r[0]}' -> 映射为 Class {r[1]}")
    print("-" * 30)

    # 2. 扫描文件并尝试匹配
    if not os.path.exists(DATA_DIR):
        print(f"❌ 找不到数据目录: {DATA_DIR}")
        return

    files = [f for f in os.listdir(DATA_DIR) if f.endswith(EXT)]
    print(f"📂 扫描到 {len(files)} 个数据文件。开始模拟匹配...\n")

    match_stats = {}  # 统计每个类匹配了多少文件
    no_match_count = 0

    # 只展示前 20 个文件的匹配详情，避免刷屏
    shown_count = 0

    for f_name in files:
        matched_label = None
        matched_keyword = None

        # --- 模拟 utils.search_label 的逻辑 ---
        for parts in rules:
            if len(parts) >= 2:
                keyword = parts[0]
                label = int(parts[1])
                if keyword in f_name:  # 核心匹配逻辑：文件名包含关键词
                    matched_label = label
                    matched_keyword = keyword
                    break  # 找到第一个匹配就停止
        # ------------------------------------

        # 统计
        if matched_label is not None:
            match_stats[matched_label] = match_stats.get(matched_label, 0) + 1
            if shown_count < 15:
                print(f"✅ [Class {matched_label}] 文件 '{f_name}' (命中: '{matched_keyword}')")
                shown_count += 1
        else:
            no_match_count += 1
            if shown_count < 15:  # 没匹配上的也打印几个看看
                print(f"❌ [未匹配] 文件 '{f_name}'")
                shown_count += 1

    print(f"\n... (剩余 {len(files) - shown_count} 个文件省略)")
    print("-" * 30)
    print("📊 最终匹配统计 (如果是健康的，每个 Class 应该都有几百个文件):")
    for cls in sorted(match_stats.keys()):
        print(f"   Class {cls}: {match_stats[cls]} 个文件")

    print(f"   ❌ 未匹配: {no_match_count} 个文件")

    if len(match_stats) <= 1:
        print("\n🚨【诊断结论】: 问题确认！只有一个类别被匹配到了。")
        print("   请修改 apps_labeled.txt，确保关键词能覆盖所有文件名。")
    else:
        print("\n✅【诊断结论】: 看起来分布挺正常的，请检查是否之前生成脚本没跑完？")


if __name__ == "__main__":
    check()