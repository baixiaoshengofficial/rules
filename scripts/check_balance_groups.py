#!/usr/bin/env python3
"""Check a generated Mihomo subscription for empty load-balance groups."""
import argparse
from pathlib import Path

import yaml


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    args = parser.parse_args()
    try:
        config = yaml.safe_load(args.config.read_text())
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        parser.exit(2, f"无法读取配置（{type(exc).__name__}）\n")
    if not isinstance(config, dict) or not isinstance(config.get("proxy-groups"), list):
        parser.exit(2, "需要转换后的 Mihomo YAML，且包含 proxy-groups 列表\n")
    affected = []
    for group in config["proxy-groups"]:
        if not isinstance(group, dict):
            parser.exit(2, "proxy-groups 中含无效条目\n")
        if group.get("type") == "load-balance" and group.get("proxies") == ["DIRECT"]:
            if not any(group.get(k) for k in ("use", "include-all", "include-all-proxies",
                                              "include-all-providers")):
                affected.append(group.get("name", "（未命名）"))
    if affected:
        parser.exit(1, "以下均衡组只有 DIRECT，请检查订阅节点及地区筛选：\n"
                    + "\n".join(map(str, affected)) + "\n")
    print("未发现仅含 DIRECT 的均衡组")


if __name__ == "__main__":
    main()
