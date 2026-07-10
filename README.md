# VideoDownloader

Windows 下一键下载网络视频的小工具。B 站走 BBDown，其他站点走 yt-dlp 通用模式，尽量下载最高可用画质。

**[⬇️ 下载最新版（GitHub Releases）](https://github.com/xy449/VideoDownloader/releases/latest)**

**平台：** Windows 10/11  
**语言：** 命令行（cmd / PowerShell）

---

## 普通用户：下载即用

### 1. 获取发布包

在 [GitHub Releases 页面](https://github.com/xy449/VideoDownloader/releases) 下载 **`VideoDownloader-portable.zip`**。

或直接打开 [最新版本](https://github.com/xy449/VideoDownloader/releases/latest) 下载。

> 仓库内不含 zip（体积约 100 MB），请从 Releases 获取。

### 2. 解压并运行

解压到任意目录，在文件夹地址栏输入 `cmd` 回车：

```bat
VideoDownloader.exe "https://www.youtube.com/watch?v=xxx"
VideoDownloader.exe "https://www.bilibili.com/video/BVxxx"
VideoDownloader.exe -f urls.txt
```

解压包内 **`使用说明.txt`** 有完整操作说明。

### 3. 视频保存位置

```
解压目录/output/hq/
```

---

## 功能概览

| 链接类型 | 处理方式 |
|----------|----------|
| Bilibili | BBDown，高清需扫码登录（自动弹窗） |
| YouTube / 抖音 / Twitter 等 | yt-dlp 通用模式 |
| 不支持的站点 | yt-dlp 报错，属正常情况 |

**特性：**

- 内置 Node.js / ffmpeg / yt-dlp，无需单独安装
- 视频保存在 exe 同目录
- 支持批量下载（`-f urls.txt`）
- B 站首次下载高清自动弹出二维码窗口

---

## 常用命令

```bat
:: 单个链接（链接必须用双引号，尤其含 & 时）
VideoDownloader.exe "https://www.youtube.com/watch?v=xxx&list=LL"

:: 批量（复制 urls.example.txt 为 urls.txt 后编辑）
VideoDownloader.exe -f urls.txt

:: B 站提前登录
VideoDownloader.exe --login

:: 自定义输出目录
VideoDownloader.exe -o "D:\Videos" "链接"
```

PowerShell 用户：**URL 含 `&` 时必须加双引号**，否则会报 `list=LL` 错误。

---

## 开发者：从源码打包

### 环境要求

- Windows 10/11
- Python 3.10+
- 可访问 GitHub（下载 Node / ffmpeg / yt-dlp / BBDown）

### 一键打包

```bat
app\build.bat
```

或：

```powershell
powershell -ExecutionPolicy Bypass -File app\build.ps1
```

### 打包产物（在 `dist/` 目录）

| 文件 | 说明 |
|------|------|
| `VideoDownloader.exe` | 主程序（约 11 MB） |
| `runtime/` | 运行库（Node + ffmpeg + yt-dlp） |
| `使用说明.txt` | 随包分发的用户手册 |
| `urls.example.txt` | 批量链接模板 |
| `VideoDownloader-portable.zip` | **推荐上传至 GitHub Releases** |

详细步骤见 [docs/BUILD.md](docs/BUILD.md)，发布流程见 [docs/RELEASE.md](docs/RELEASE.md)。

---

## 项目结构

```
video-downloader/
├── README.md              # 本文件（GitHub 主页）
├── 使用说明.txt            # 打包进 zip，给最终用户
├── urls.example.txt       # 批量链接模板
├── app/
│   ├── main.py            # 程序源码
│   ├── build.ps1          # 打包脚本
│   └── build.bat          # 打包入口
├── docs/
│   ├── BUILD.md           # 打包说明
│   └── RELEASE.md         # GitHub 发布说明
└── dist/                  # 打包输出（不提交 git）
```

---

## 常见问题

| 问题 | 处理 |
|------|------|
| 找不到 runtime | 确保 `runtime/` 与 exe 同目录；或只发 exe 让程序首次联网下载 |
| B 站无高清 | 运行 `--login` 或下载 B 站链接时扫码 |
| PowerShell 报 list=LL | URL 加双引号 |
| Windows 拦截 exe | 「更多信息」→「仍要运行」 |
| 某网站下载失败 | yt-dlp 不支持或需登录 Cookie |

---

## 依赖说明

本工具整合以下开源组件（运行时自动下载或打包内置）：

- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [BBDown](https://github.com/nilaoda/BBDown)
- [Node.js](https://nodejs.org/)
- [ffmpeg](https://ffmpeg.org/)

请遵守各平台服务条款，仅下载有权保存的内容。
