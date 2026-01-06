import os
import sys
import argparse
from pathlib import Path
from datetime import datetime


def bin_to_c_array(data: bytes, args):
    if not args.name.isidentifier():
        raise ValueError("Error: '{args.name}' is not a valid C identifier.")
    lines = [f"// Auto-generated from {args.file} on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
             f"// Command: {' '.join(sys.argv)}\n", ""]

    hex_prefix = "0x"
    fmt = "{:02x}"

    lines.append(f"// {args.file} ({len(data)} bytes)")
    lines.append(f"const unsigned char {args.name}[] = {{")

    for i in range(0, len(data), args.width):
        chunk = data[i:i + args.width]
        line = "    " + ", ".join(f"{hex_prefix}{fmt.format(b)}" for b in chunk)
        lines.append(f"{line}{',' if i + args.width < len(data) else ''}")
    lines.append("};")

    try:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"✅ 已生成: {args.output} ({len(data)} bytes → {len(lines)} 行)")
    except OSError as e:
        print(f"❌ 写入文件失败: {e}", file=sys.stderr)
        sys.exit(1)


def bin_to_dat_file(data: bytes, args):
    # dat-file：纯十六进制文本，每行 16 字节空格分隔（类似 objdump -d 输出）
    lines = []
    hex_prefix = ""
    fmt = "{:02x}"
    for i in range(0, len(data), args.width):
        chunk = data[i:i + args.width]
        line = " ".join(f"{hex_prefix}{fmt.format(b)}" for b in chunk)
        lines.append(line)


    try:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"✅ 已生成: {args.output} ({len(data)} bytes → {len(lines)} 行)")
    except OSError as e:
        print(f"❌ 写入文件失败: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="将bin文件转换成其他文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
    python binconvert.py example.bin -t c-arrary -o example -n example_data -w 16
    python binconvert.py example.bin -t dat-file -o example -w 16    
    """,
    )

    parser.add_argument("file",
                        help="Input binary file path. eg: example.bin")
    parser.add_argument("-t", "--target",
                        choices=["c-array", "dat-file"],
                        required=True,
                        help="目标生成文件类型，支持生成C语言头文件数组， dat文本文件")

    parser.add_argument("-o", "--output",
                        help="最终输出文件名")
    parser.add_argument("-n", "--name", default="binary_data",
                        help="C数组名称. 默认 'binary_data'.")
    parser.add_argument("-w", "--width", type=int, default=16,
                        help="转换后文件每行数据个数. 默认是每行16个数据.")

    args = parser.parse_args()

    # 读取bin文件数据
    try:
        with open(args.file, "rb") as f:
            data = f.read()
    except FileNotFoundError:
        parser.error(f"Input file '{args.file}' not found.")
        sys.exit(1)
    except Exception as e:
        parser.error(f"Failed to read '{args.file}': {e}")
        sys.exit(1)

    # 定义 target 对应的处理器函数
    handlers = {
        "c-array": bin_to_c_array,
        "dat-file": bin_to_dat_file,
    }

    # 分发执行
    try:
        handlers[args.target](data, args)
    except Exception as e:
        parser.error(f"Error in {args.target!r} mode: {e}")
        sys.exit(1)







if __name__ == "__main__":
    main()
