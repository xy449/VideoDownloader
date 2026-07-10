# GitHub 发布说明

本文档说明如何将 VideoDownloader 发布到 GitHub Releases。

---

## 首次上传仓库

### 1. 初始化仓库（仅首次）

在项目根目录 `video-downloader/`：

```bat
git init -b main
git add .
git commit -m "初始提交：VideoDownloader 源码与文档"
```

### 2. 创建 GitHub 远程仓库

在 GitHub 新建空仓库（例如 `VideoDownloader`），然后：

```bat
git remote add origin https://github.com/你的用户名/VideoDownloader.git
git push -u origin main
```

> **注意：** 不要提交 `dist/VideoDownloader-portable.zip` 等大文件到 main 分支，应通过 Releases 分发。

---

## 每次发新版本

### 1. 打包

```bat
app\build.bat
```

确认生成：`dist/VideoDownloader-portable.zip`

### 2. 提交源码变更（如有）

```bat
git add .
git commit -m "更新：简要说明本次改动"
git push
```

### 3. 创建 GitHub Release

**网页操作：**

1. 打开仓库 → **Releases** → **Draft a new release**
2. Tag：`v1.0.0`（按语义化版本递增）
3. Title：`VideoDownloader v1.0.0`
4. 描述示例：

   ```markdown
   ## 下载
   下载 **VideoDownloader-portable.zip**，解压即用，无需安装 Node.js。

   ## 用法
   VideoDownloader.exe "视频链接"
   详见压缩包内 使用说明.txt

   ## 更新
   - 通用模式：支持 yt-dlp 可识别的多数网站
   - B 站高清自动弹窗登录
   - 视频保存至 exe 同目录 output/hq/
   ```

5. 上传附件：`dist/VideoDownloader-portable.zip`
6. 发布

**命令行（需安装 gh）：**

```bat
gh release create v1.0.0 dist/VideoDownloader-portable.zip ^
  --title "VideoDownloader v1.0.0" ^
  --notes "下载 VideoDownloader-portable.zip 解压即用。详见压缩包内使用说明.txt。"
```

---

## 仓库应包含 / 不应包含

| 应提交（源码） | 不应提交（生成物） |
|----------------|-------------------|
| `app/main.py` | `dist/*.exe` |
| `app/build.ps1` | `dist/runtime/` |
| `README.md` | `dist/*.zip` |
| `使用说明.txt` | `build/` |
| `urls.example.txt` | `output/` |
| `docs/` | `tools/BBDown.data`（登录 Cookie） |

---

## README 与压缩包内说明的分工

| 文件 | 读者 | 位置 |
|------|------|------|
| `README.md` | GitHub 访客、开发者 | 仓库根目录 |
| `使用说明.txt` | 解压后最终用户 | 打包进 zip |
| `docs/BUILD.md` | 维护者 | 仓库 docs/ |
| `docs/RELEASE.md` | 维护者 | 仓库 docs/ |

修改用户-facing 说明时，同步更新 `使用说明.txt`，然后重新打包 zip。

---

## 版本号建议

- `v1.0.0` — 首次公开发布
- `v1.0.1` — 修复 bug、文档更新
- `v1.1.0` — 新功能（如播放列表支持）
- `v2.0.0` — 不兼容的大改动

每次发 Release 前在本地测试 zip 解压运行是否正常。
