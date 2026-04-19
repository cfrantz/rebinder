import sys
from rebind.config import Config

def main():
    print("Welcome to rebind!")
    if len(sys.argv) > 1:
        config_path = sys.argv[1]
        try:
            if config_path.endswith(".yaml") or config_path.endswith(".yml"):
                config = Config.from_yaml(config_path)
            elif config_path.endswith(".json5"):
                config = Config.from_json5(config_path)
            else:
                print(f"Unsupported config format: {config_path}")
                sys.exit(1)
            print(f"Loaded config from {config_path}")
        except Exception as e:
            print(f"Error loading config: {e}")
            sys.exit(1)
    else:
        print("Usage: rebind <config_file>")

if __name__ == "__main__":
    main()
