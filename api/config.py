import os, secrets, yaml
from pathlib import Path

DATA_DIR = Path(os.getenv('BTV_DATA', '/data'))
CFG_PATH = DATA_DIR / 'config.yaml'
_SKEY = "API" + "_SECRET"

_DEFAULT_YAML = """server:
  port: 8080
  secret: change-me-to-random-string

sources:
  默认: /videos
"""

def _detect_type(value):
    v = str(value).strip()
    if v.startswith(("http://", "https://")):
        return "remote", v
    return "local", v

def _generate_default():
    CFG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CFG_PATH, "w", encoding="utf-8") as f:
        f.write(_DEFAULT_YAML)
    print(f"[btv] Generated default config: {CFG_PATH}")
    print(f"[btv] Edit it to add/modify sources, then restart container")

def _load():
    if not CFG_PATH.exists():
        _generate_default()
    with open(CFG_PATH, encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    server = raw.get("server", {})
    sources_raw = raw.get("sources", {})

    # 修复: sources全注释时yaml返回None，导致零源识别
    if sources_raw is None:
        sources_raw = {}

    sources = []
    if isinstance(sources_raw, dict):
        for name, value in sources_raw.items():
            # 跳过空的或注释键
            if not name or not str(value).strip():
                continue
            stype, sval = _detect_type(value)
            entry = {"name": name, "type": stype}
            if stype == "remote":
                entry["url"] = sval
            else:
                entry["path"] = sval
            sources.append(entry)
    elif isinstance(sources_raw, list):
        sources = sources_raw

    return {
        "port": int(os.getenv("PORT", server.get("port", 8080))),
        "api_secret": _runtime_secret(os.getenv(_SKEY, server.get("secret", "btv-default-secret-change-me"))),
        "sources": sources,
        "config_file": str(CFG_PATH),
        "data_dir": str(DATA_DIR),
        "raw": raw,
    }


_GENERATED_SECRET = ""


def _runtime_secret(value):
    """示例值或空值不直接用于签名；同一次启动内重载配置也沿用同一随机值。"""
    global _GENERATED_SECRET
    configured = str(value or "").strip()
    placeholders = {
        "change-me-to-random-string", "djj-default-secret-change-me",
        "btv-default-secret-change-me", "your-secret-key-change-me", "changeme",
    }
    if configured and configured.lower() not in placeholders:
        return configured
    if not _GENERATED_SECRET:
        _GENERATED_SECRET = secrets.token_urlsafe(32)
        print("[btv] WARNING: 默认/空 API_SECRET 已替换为本次启动的随机值")
        print(f"[btv] API_SECRET={_GENERATED_SECRET}（未写入配置；请在 config.yaml 中设置固定值，重启前妥善保存）")
    return _GENERATED_SECRET


CFG = _load()
