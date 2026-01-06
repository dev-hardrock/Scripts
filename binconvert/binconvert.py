import os
import sys
import argparse
from pathlib import Path

def bin_to_c_array(
    input_bin: str,
    output_c: str,
    array_name: str = "binary_data",
    max_line_bytes: int = 12
):
    with open(input_bin, "rb") as f:
        data = f.read()

    with open(output_c, "w", encoding="utf-8") as f:
        f.write(f"// Auto-generated from {input_bin}\n")
        f.write(f"const unsigned char {array_name}[] = {{\n")

        for i in range(0, len(data), max_line_bytes):
            chunk = data[i:i + max_line_bytes]
            line = "    " + ", ".join(f"0x{b:02x}" for b in chunk)
            if i + max_line_bytes < len(data):
                line += ","
            f.write(line + "\n")

        f.write(f"}};\n")
        f.write(f"const size_t {array_name}_size = sizeof({array_name});\n")




def main():
    parser = argparse.ArgumentParser(
        description="Convert a binary file to a C array.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Example usage:
    python bin2c.py example.bin -o example.h -n example_data    
    """,
    )

    parser.add_argument("input",
                        help="Input binary file path. eg: example.bin")
    parser.add_argument("-o", "--output",
                        help="Output C file path. eg: example.h")
    parser.add_argument("-n", "--name", default="binary_data",
                        help="C array name. Default is 'binary_data'.")
    parser.add_argument("-l", "--line-bytes", type=int, default=16,
                        help="Number of bytes per line in the C array. Default is 16.")
    parser.add_argument("--lowercase", action="store_true",
                        help="Use lowercase hex digits in the output. eg: 0x4a,default(0x4A)")

    parser.add_argument("--no-comment", action="store_true",
                        help="Do not include the auto-generated comment in the output file.")

    args = parser.parse_args()

    if not args.name.isidentifier():
        parser.error("Error: '{args.name}' is not a valid C identifier.")
        sys.exit(1)

    try:
        with open(args.input, "rb") as f:
            data = f.read()
    except OSError as e:
        print(f"Error reading input file: {e}")
        sys.exit(1)

    lines = []

    if not args.no_comment:
        from datetime import datetime
        lines.append(f"// Auto-generated from {args.input} on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        lines.append(f"// Command: {' '.join(sys.argv)}\n")
        lines.append("")

    hex_prefix = "0x"
    fmt = "{:02x}" if not args.lowercase else "{:02X}"

    lines.append(f"// {args.input} ({len(data)} bytes)")
    lines.append(f"const unsigned char {args.name}[] = {{")
    for i in range(0, len(data), args.line_bytes):
        chunk = data[i:i + args.line_bytes]
        line = "    " + ", ".join(f"{hex_prefix}{fmt.format(b)}" for b in chunk)
        lines.append(f"{line}{',' if i + args.line_bytes < len(data) else ''}")
    lines.append("};")

    try:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print(f"✅ 已生成: {args.output} ({len(data)} bytes → {len(lines)} 行)")
    except OSError as e:
        print(f"❌ 写入文件失败: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()