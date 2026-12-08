"""CLI interface for the configuration language translator."""
import sys
from src.translator import translate

EXIT_SUCCESS = 0
EXIT_FAILURE = 1

def main() -> int:
    """Read from stdin, translate, and print to stdout."""
    source_code = sys.stdin.read()
    
    if not source_code.strip():
        print("Error: Empty input", file=sys.stderr)
        return EXIT_FAILURE

    try:
        xml_output = translate(source_code)
        print(xml_output)
        return EXIT_SUCCESS
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return EXIT_FAILURE
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return EXIT_FAILURE

if __name__ == "__main__":
    sys.exit(main())