# 打包说明

本文档面向维护者：如何从源码生成 `VideoDownloader-portable.zip`。

---

## 前置条件

| 项目 | 要求 |
|------|------|
| 系统 | Windows 10/11 |
| Python | 3.10 及以上 |
| 网络 | 可访问 nodejs.org、GitHub |
| 磁盘 | 约 500 MB 临时空间 |

首次打包会自动安装 PyInstaller：

```bat
pip install -U pyinstaller
```

---

## 一键打包

在项目根目录执行：

```bat
app\build.bat
```

脚本依次完成：

1. 下载 Node.js v22.17.0 便携版（win-x64）
2. 下载 ffmpeg 8.1.2 essentials 版
3. 下载 yt-dlp.exe
4. 精简 runtime（仅保留 node.exe、ffmpeg.exe）
5. PyInstaller 打包 `app/main.py` → `VideoDownloader.exe`
6. 复制 `使用说明.txt`、`urls.example.txt` 到 dist
7. 生成 `dist/VideoDownloader-portable.zip`

---

## 产物说明

```
dist/
├── VideoDownloader.exe          # 约 11 MB，不含 runtime
├── runtime/
│   ├── node/node.exe
│   ├── ffmpeg/bin/ffmpeg.exe
│   └── yt-dlp.exe
├── 使用说明.txt
├── urls.example.txt
└── VideoDownloader-portable.zip # 约 100 MB，发布用
```

### 两种分发方式

| 方式 | 内容 | 适用场景 |
|------|------|----------|
| 完整 zip | exe + runtime + 说明 | 离线即用，**推荐** |
| 仅 exe | 只有 VideoDownloader.exe | 体积小；首次运行自动下载 runtime（需联网） |

---

## 手动测试

解压 zip 或进入 dist 目录：

```bat
cd dist
VideoDownloader.exe "https://www.youtube.com/watch?v=j5-yKhDd64s"
```

检查 `dist\output\hq\` 是否生成 mp4。

B 站测试：

```bat
VideoDownloader.exe "https://www.bilibili.com/video/BV1Fo4y1v7Pk/"
```

首次会弹窗扫码登录。

---

## 不提交到 Git 的文件

以下由打包生成，已在 `.gitignore` 中排除：

- `build/` — PyInstaller 缓存
- `runtime/` — 构建用 runtime 源
- `dist/*` — exe、runtime、zip
- `output/` — 测试下载的视频
- `tools/` — BBDown 登录缓存

---

## 修改版本号 / 依赖版本

编辑 `app/main.py` 顶部常量：

```python
NODE_URL = "https://nodejs.org/dist/v22.17.0/..."
FFMPEG_URL = "https://github.com/GyanD/codexffmpeg/releases/download/8.1.2/..."
```

同步修改 `app/build.ps1` 中对应 URL 与解压目录名。

---

## 故障排查

| 现象 | 处理 |
|------|------|
| PyInstaller 失败 | 确认 Python 3.10+，`pip install -U pyinstaller` |
| 下载 Node/ffmpeg 超时 | 检查网络/代理，或手动下载后放入 `runtime/` |
| dist 无法删除 | 关闭正在运行的 VideoDownloader.exe |
| zip 过大 | 正常；runtime 含 node.exe（约 85 MB）+ ffmpeg（约 100 MB） |
