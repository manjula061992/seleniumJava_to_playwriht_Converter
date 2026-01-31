import sys
from pathlib import Path

def parse_java_stub(file_path):
    p = Path(file_path)
    if not p.exists():
        print(f"File not found: {file_path}")
        return 1
    print(f"Parsing (stub) {file_path} -> producing AST placeholder")
    return 0

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python parser_stub.py <java-file>")
        sys.exit(2)
    sys.exit(parse_java_stub(sys.argv[1]))
