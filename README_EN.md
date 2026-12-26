# 📺 BTV

### ✨ Bilibili-Style · Fullscreen Random Video Player ✨

🚀 Self-Hosted · 🐳 Zero-Config Deploy · 📱 Mobile Gestures · ⌨️ PC Keyboard Controls · 🔀 Multi-Source Fusion

**English | [中文](./README.md)**

---

## 🎯 Overview

BTV is a **Bilibili-inspired dark-theme fullscreen random short video player** — browse your own video library just like scrolling Bilibili! 🖥️

- 🏠 **Local Mounts** — Mount NAS/hard drive video directories to the container, get your own private cinema instantly
- 🌐 **Remote Fusion** — Supports 302 redirect / JSON API / direct stream / HTML page auto-detection for remote sources
- 🔒 **Secure Playback** — HMAC-signed token mechanism, never exposes real file paths, safe to share
- 🔄 **Smart Transcoding** — Non-H.264 videos auto-transcoded via ffmpeg in real-time; black-screen auto-retry with transcoding
- 📱 **Mobile Gestures** — Swipe up/down for stepless volume, swipe left/right to drag-seek, tap for controls, double-tap to pause or toggle orientation, long-press for 2× speed
- ⌨️ **PC Keyboard** — Space / Arrow keys / F / V / Scroll wheel… full keyboard control

---

## 🌟 Features

| 🎨 Feature | 📝 Description |
|-----------|----------------|
| 🎭 Bilibili Dark Theme | DS-DIGIT font + dark background, immersive playback experience |
| 📱 Mobile Gestures | Progress bar drag / swipe up-down for stepless volume / swipe left-right to drag-seek / tap for controls / double-tap pause or orientation / long-press 2× speed |
| ⌨️ PC Keyboard Controls | Space pause · ←→ seek 5s · ↑↓ volume · F fullscreen · V mute · Scroll volume |
| 🔀 Multi-Source Fusion | Local directory + remote API hybrid sources, 302 / JSON / MP4 / HTML 4 types auto-detected |
| 🔄 Smart Transcoding | ffmpeg real-time codec detection, non-H.264 auto-transcode; container formats (AVI/MKV/MOV/FLV) auto-transcode |
| 🔒 Secure Playback | HMAC-SHA256 signed tokens, real paths never exposed |
| 🎯 One-Click Deploy | Docker image `lzylipu/btv:latest`, up in 30 seconds |
| 🐙 Multi-Arch Support | `linux/amd64` + `linux/arm64`, NAS / Raspberry Pi compatible |

---

## 🎨 UI & Responsive

### Liquid-glass control bar 🧊

The bottom control bar is **real WebGL refraction** (`web/js/liquidglass.js`, no third-party runtime dependency), not a CSS blur:

- The glass layer `#lgBar` is positioned from the measured rect of `#barCard` by `glass-init.js`, and re-aligns on rotation, window resize and transition end
- Lenses sample the current video frame and refresh at 24 fps while playing; **rendering stops completely when the bar hides**, so no idle GPU cost
- Auto-hides after 3 s during playback; **stays visible while paused**
- On portrait phones the 16:9 video is centered, so the bar sits on the black letterbox area — pure refraction of black is still black. Portrait therefore adds a very light frost fill, a hairline top highlight and a 1 px border (`@media (max-aspect-ratio: 1/1)`); landscape and desktop keep pure refraction

### Desktop / mobile layout 📐

| Form | Rule | Behaviour |
|------|------|-----------|
| Phone portrait | `max-width: 768px` | Tighter card, larger buttons, volume slider hidden, bar respects safe area |
| Phone landscape | `(max-height: 520px) and (pointer: coarse)` | Same mobile styling (landscape CSS width is 840–932 px, a width-only query misses it) |
| Desktop | none of the above | Control card capped at 740 px and centered, thicker progress bar on hover, expandable slider |

- Bottom padding includes `env(safe-area-inset-bottom)` to clear the gesture bar and notch
- No page reload on form change: the glass layer repositions on `resize` / `orientationchange` / `transitionend`

---

## 🚀 Quick Start

### 📦 Docker One-Liner

```bash
docker run -d --name btv \
  -p 8080:8080 \
  -v btv-data:/data \
  -v /your/video/dir:/videos:ro \
  -e API_SECRET=$(openssl rand -hex 16) \
  lzylipu/btv:latest
```

Open `http://<IP>:8080` in your browser 🎉 Auto-adapts to mobile and desktop!

> 💡 Config file `/data/config.yaml` is auto-generated on first start. Edit and restart the container to apply.

---

## 📋 Deployment

### 🐳 Docker Compose (Recommended 👍)

```bash
# 1️⃣ Clone & copy environment file
git clone https://github.com/lzylipu/btv.git
cd btv

# 2️⃣ Fill in the secret
cp .env.example .env
# Edit .env, replace API_SECRET with a random string
# Recommended: openssl rand -hex 16

# 3️⃣ Start!
docker compose up -d
```

### 🐳 Docker Run

```bash
docker run -d \
  --name btv \
  --restart unless-stopped \
  --log-opt max-size=10m --log-opt max-file=3 \
  -e TZ=Asia/Shanghai \
  -e API_SECRET=your-secret-here \
  -p 8080:8080 \
  -v /path/to/btv/data:/data \
  -v /path/to/videos:/videos:ro \
  lzylipu/btv:latest
```

### 🔑 Environment Variables

| 📛 Variable | 🔧 Default | 📝 Description |
|-------------|-----------|----------------|
| `API_SECRET` | ⚠️ **Must change** | HMAC signing key. Generate with `openssl rand -hex 16` |
| `PORT` | `8080` | Server listen port |
| `TZ` | — | Timezone, e.g. `Asia/Shanghai` |
| `BTV_DATA` | `/data` | Data directory (contains auto-generated `config.yaml`) |

### 📂 Volume Mounts

| 📁 Mount | 📝 Description |
|----------|----------------|
| `/data` | Config persistence (`config.yaml` auto-generated here) |
| `/videos` | Local video directory (recommend `:ro` for read-only) |

> 💡 **Multi-directory Mount**: Mount sub-directories for categories, e.g. `-v /path/to/dance:/videos/dance:ro`

---

## 🎛️ Configuration

Edit `/data/config.yaml`, then restart the container to apply:

```yaml
server:
  port: 8080
  secret: change-me-to-random-string

sources:
  # 📂 --- Local directories (start with /) ---
  Default: /videos
  # Dance: /videos/dance
  # Funny: /videos/funny

  # 🌐 --- Remote sources (start with http, no API key needed, auto-detected) ---
  Girls: https://tmini.net/api/meinv?mp4=json&r=
  Random: https://api.yujn.cn/api/zzxjj.php
```

> 📖 See [`config.example.yaml`](./config.example.yaml) for more examples

### 🌐 Remote Source Auto-Detection

BTV automatically detects remote API response types — no manual configuration needed:

| 🔖 Type | 🔍 Detection Method | 🌍 Example Site |
|---------|---------------------|-----------------|
| 🔀 302 Redirect | `Location` header points to mp4 | `v.nrzj.vip` |
| 📄 JSON API | Returns `{url:...}` / `{video_url:...}` / `{data:{link:...}}` | `tmini.net` |
| 🎬 Direct MP4 Stream | Returns `video/*` Content-Type | `api.yujn.cn` |
| 📝 HTML Page | Extracts `<video src="...">` tag | `tucdn.wpon.cn` |

---

## 🎮 Controls

### 📱 Mobile Gestures

| 👆 Gesture | ⚡ Action |
|-----------|----------|
| Drag progress bar / swipe left-right on video | Seek playback position |
| Swipe up/down anywhere | Stepless volume adjustment 🔊 (up = louder, down = quieter) |
| Swipe left | Fast-forward with drag preview ⏩ |
| Swipe right | Rewind with drag preview ⏪ |
| Drag progress bar | Seek directly |
| Single tap | Show controls when hidden / hide when shown |
| Double tap while controls shown | Pause / Play ⏯️ |
| Double tap while controls hidden | Toggle landscape/fullscreen 🖥️ |
| Long press | Temporary 2× speed, restore on release |
| 🎲 Button | Random next video |

### 🖥️ Desktop Keyboard Shortcuts

| ⌨️ Shortcut | ⚡ Action |
|-------------|----------|
| `Space` | Pause / Play ⏯️ |
| `←` / `→` | Seek back / forward 5s ⏪⏩ |
| `↑` / `↓` | Volume up / down 🔊🔉 |
| `F` | Fullscreen 🖥️ |
| `V` | Mute toggle 🔇 |
| Scroll wheel | Volume adjustment 🔊 |
| Click progress bar | Jump to position |

---

## 🔌 API Endpoints

| 🛣️ Endpoint | 📝 Description | 📋 Parameters |
|-------------|----------------|---------------|
| `GET /api/random` | Get a random video token | `source` (optional): source name |
| `GET /api/play` | Play video | `token`: video token; `transcode` (optional): force transcoding |
| `GET /api/sources` | List all sources with stats | — |

### 📖 API Usage Flow

1. Call `/api/random` to get an HMAC-signed playback token
2. Use `/api/play?token=xxx` to play the video
3. Local videos return `FileResponse` / remote videos return `302` redirect
4. If playback shows a black screen, the frontend auto-retries with `transcode=1` for ffmpeg transcoding

---

## 📁 Project Structure

```
btv/
├── 📂 api/                        # 🔧 Backend Python modules
│   ├── 📄 __init__.py             # Package init
│   ├── 📄 auth.py                 # 🔒 HMAC token generation & validation
│   ├── 📄 config.py               # ⚙️ Config loading (YAML + env vars)
│   ├── 📄 scanner.py              # 🔍 Video source scanning & indexing
│   └── 📄 server.py               # 🚀 FastAPI main service (routes + transcoding)
├── 📂 web/                        # 🎨 Frontend static assets
│   ├── 📄 index.html              # 📺 Main page (Bilibili dark theme + gesture/keyboard)
│   ├── 📂 css/
│   │   └── 📄 style.css           # 🎭 Stylesheet
│   └── 📂 img/
│       ├── 🖼️ favicon.ico          # Favicon
│       └── 🖼️ logo.png            # Logo image
├── 📂 .github/workflows/          # 🤖 CI/CD
│   └── 📄 docker.yml              # 🐳 Docker multi-arch build & push
├── 🐳 Dockerfile                  # Container build (Python 3.12 + ffmpeg)
├── 🐳 docker-compose.yml         # Docker Compose orchestration
├── ⚙️ config.example.yaml         # Config example
├── 🔑 .env.example                # Environment variable example
├── 📦 pyproject.toml              # Python project config
├── 📄 .dockerignore               # Docker build exclusions
├── 📄 .gitignore                  # Git ignore rules
├── 📄 LICENSE                     # MIT License
├── 📄 README.md                   # Chinese Documentation
└── 📄 README_EN.md                # English Documentation (this file)
```

### 🔑 Core Modules

| 📄 File | 📝 Description |
|---------|----------------|
| [`api/server.py`](./api/server.py) | FastAPI main app: defines routes `/api/random`, `/api/play`, `/api/sources`; implements remote source fetching, ffmpeg transcoding, video playback |
| [`api/auth.py`](./api/auth.py) | Token mechanism: HMAC-SHA256 signing & validation, local/remote token registration and resolution |
| [`api/config.py`](./api/config.py) | Config management: loads `config.yaml`, auto-detects source type (local/remote), supports environment variable overrides |
| [`api/scanner.py`](./api/scanner.py) | Video indexing: recursively scans local directories, identifies video files (mp4/avi/mkv/mov/webm/flv), builds random index |
| [`web/index.html`](./web/index.html) | Frontend page: Bilibili dark UI, mobile gesture recognition, PC keyboard listener, video player control logic |

---

## 🛠️ Tech Stack

| 🖥️ Layer | 🔧 Technologies |
|----------|------------------|
| 🐍 Backend | Python 3.12 · FastAPI · uvicorn · httpx · PyYAML |
| 🎬 Transcoding | ffmpeg (built into container, auto-transcode non-H.264) |
| 🎨 Frontend | Vanilla HTML / CSS / JS (zero frameworks, Bilibili dark theme) |
| 🐳 Deployment | Docker · Docker Compose · GitHub Actions CI/CD |
| 🏗️ Architecture | `linux/amd64` + `linux/arm64` multi-platform support |

---

## 🤝 Contributing & Feedback

- 🐛 Found a bug? [Open an Issue](https://github.com/lzylipu/btv/issues)
- 💡 Have a suggestion? [Start a Discussion](https://github.com/lzylipu/btv/discussions)
- 🛠️ Want to contribute? Pull Requests are welcome!

---

## 📄 License

This project is licensed under the [MIT License](./LICENSE) — free to use, modify, and distribute 🎉

---

**⭐ If BTV helps you, give it a Star! ⭐**

Made with ❤️ by [lzylipu](https://github.com/lzylipu)

