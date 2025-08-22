import argparse
from udp_studio.app import run

def main():
    p = argparse.ArgumentParser(prog="udp_studio", description="UDP/TCP plotting studio")
    p.add_argument("--config", "-c", default="config.yaml", help="Path to YAML config")
    args = p.parse_args()
    run(args.config)

if __name__ == "__main__":
    main()

