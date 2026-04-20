import sys
import argparse
import json5
from rebind.config import Config
from rebind.parser import Parser

def main():
    # Split arguments into rebind args and cflags (after --)
    rebind_argv = sys.argv[1:]
    cflags = []
    if "--" in rebind_argv:
        idx = rebind_argv.index("--")
        cflags = rebind_argv[idx+1:]
        rebind_argv = rebind_argv[:idx]

    parser = argparse.ArgumentParser(description="rebind: C/C++ language binding generator")
    parser.add_argument("--config", "-c", required=True, help="Path to the configuration file (YAML or JSON5)")
    parser.add_argument("--dump-ir", action="store_true", help="Dump the parsed IR to stdout as JSON5")
    parser.add_argument("--lang", "-l", choices=["rust"], help="Target language for code generation")
    parser.add_argument("--output", "-o", help="Path to the output file (default: stdout)")
    parser.add_argument("headers", nargs="+", help="C/C++ header files to parse")

    args = parser.parse_args(rebind_argv)
    # print(f"DEBUG: args={args} cflags={cflags}")
    
    try:
        if args.config.endswith(".yaml") or args.config.endswith(".yml"):
            config = Config.from_yaml(args.config)
        elif args.config.endswith(".json5"):
            config = Config.from_json5(args.config)
        else:
            print(f"Unsupported config format: {args.config}")
            sys.exit(1)
            
        rebind_parser = Parser(config)
        rebind_parser.parse(args.headers, cflags)
        
        if args.dump_ir:
            print(json5.dumps(rebind_parser.db.to_dict(), indent=2))
            
        target_lang = args.lang or config.lang
        if not target_lang and not args.dump_ir:
            print("Error: No target language specified (use --lang or 'lang' in config)")
            sys.exit(1)

        if target_lang == "rust":
            from rebind.generator.rust import RustGenerator
            gen = RustGenerator(rebind_parser.db, config)
            output = gen.generate()
            
            if args.output:
                with open(args.output, "w") as f:
                    f.write(output)
            else:
                print(output)
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
