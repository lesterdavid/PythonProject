import os

# 这里填你报错时正在读取的文件路径
# 通常是 datasets/apps_labeled.txt 或者 datasets/apps_real.txt
TARGET_FILES = [
    "./datasets/apps_labeled.txt",
    "./datasets/apps_real.txt",
    "./datasets/apps.txt"
]


def convert_to_utf8(filepath):
    if not os.path.exists(filepath):
        return

    print(f"🔧 正在检查: {filepath}")

    try:
        # 1. 尝试以二进制读取
        with open(filepath, 'rb') as f:
            raw_data = f.read()

        content = None
        encoding_used = "unknown"

        # 2. 检测 BOM (0xFF, 0xFE 是 UTF-16 LE 的特征)
        if raw_data.startswith(b'\xff\xfe'):
            print("   -> 检测到 UTF-16 LE 编码 (PowerShell 格式)")
            content = raw_data.decode('utf-16')
            encoding_used = 'utf-16'
        elif raw_data.startswith(b'\xfe\xff'):
            print("   -> 检测到 UTF-16 BE 编码")
            content = raw_data.decode('utf-16')
            encoding_used = 'utf-16'
        elif raw_data.startswith(b'\xef\xbb\xbf'):
            print("   -> 检测到 UTF-8 BOM")
            content = raw_data.decode('utf-8-sig')
            encoding_used = 'utf-8-sig'
        else:
            # 尝试直接 utf-8
            try:
                content = raw_data.decode('utf-8')
                print("   -> 已经是 UTF-8 格式，无需转换 (或转换成功)")
            except UnicodeDecodeError:
                # 最后的尝试：GBK (中文 Windows 默认)
                try:
                    content = raw_data.decode('gbk')
                    print("   -> 检测到 GBK 编码")
                except:
                    print("❌ 无法识别文件编码！")
                    return

        # 3. 重新写入为标准 UTF-8 (无 BOM)
        if content is not None:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ 已转换为标准 UTF-8: {filepath}")

    except Exception as e:
        print(f"⚠️ 处理失败: {e}")


if __name__ == "__main__":
    for f in TARGET_FILES:
        convert_to_utf8(f)