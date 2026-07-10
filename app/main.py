#!/usr/bin/env python3
"""VideoDownloader - 轻量 exe + exe 同目录 runtime（内置 Node / ffmpeg / yt-dlp）"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request
import zipfile
from pathlib import Path


APP_NAME = "VideoDownloader"
GITHUB_BBDOWN_API = "https://api.github.com/repos/nilaoda/BBDown/releases/latest"
NODE_URL = "https://nodejs.org/dist/v22.17.0/node-v22.17.0-win-x64.zip"
NODE_INNER = "node-v22.17.0-win-x64"
FFMPEG_URL = (
    "https://github.com/GyanD/codexffmpeg/releases/download/8.1.2/"
    "ffmpeg-8.1.2-essentials_build.zip"
)
FFMPEG_INNER = "ffmpeg-8.1.2-essentials_build"
YTDLP_URL = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"


def is_frozen() -> bool:
    return getattr(sys, "frozen", False)


def exe_dir() -> Path:
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def app_root() -> Path:
    return exe_dir()


def runtime_dir() -> Path:
    return exe_dir() / "runtime"


def output_root() -> Path:
    out = exe_dir() / "output" / "hq"
    out.mkdir(parents=True, exist_ok=True)
    return out


def bbdown_root() -> Path:
    root = exe_dir() / "tools" / "BBDown"
    root.mkdir(parents=True, exist_ok=True)
    return root


def find_exe(name: str, search_dirs: list[Path]) -> Path | None:
    for d in search_dirs:
        if not d.exists():
            continue
        direct = d / name
        if direct.is_file():
            return direct
        for p in d.rglob(name):
            if p.is_file():
                return p
    return None


def download_file(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"[INFO] 下载: {url}")
    with urllib.request.urlopen(url, timeout=300) as resp:
        dest.write_bytes(resp.read())


def extract_zip(zip_path: Path, dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest)


def slim_runtime(rt: Path) -> None:
    import shutil

    ff_bin = rt / "ffmpeg" / "bin"
    for name in ("ffplay.exe", "ffprobe.exe"):
        p = ff_bin / name
        if p.is_file():
            p.unlink()
    for sub in ("doc", "presets"):
        p = rt / "ffmpeg" / sub
        if p.exists():
            shutil.rmtree(p, ignore_errors=True)

    node_dir = rt / "node"
    node_exe = node_dir / "node.exe"
    if node_exe.is_file():
        slim = rt / "_node_slim"
        if slim.exists():
            shutil.rmtree(slim, ignore_errors=True)
        slim.mkdir(parents=True, exist_ok=True)
        shutil.copy2(node_exe, slim / "node.exe")
        shutil.rmtree(node_dir, ignore_errors=True)
        slim.rename(node_dir)


def bootstrap_runtime() -> None:
    rt = runtime_dir()
    tmp = exe_dir() / "_runtime_tmp"
    tmp.mkdir(parents=True, exist_ok=True)

    print("[INFO] 首次运行：正在下载运行库到 exe 同目录 runtime/ ...")
    print("[INFO] 仅需一次，请保持网络畅通。")

    node_zip = tmp / "node.zip"
    download_file(NODE_URL, node_zip)
    node_extract = tmp / "node_extract"
    extract_zip(node_zip, node_extract)
    node_target = rt / "node"
    if node_target.exists():
        import shutil

        shutil.rmtree(node_target)
    node_target.mkdir(parents=True, exist_ok=True)
    import shutil

    shutil.copytree(node_extract / NODE_INNER, node_target, dirs_exist_ok=True)

    ff_zip = tmp / "ffmpeg.zip"
    download_file(FFMPEG_URL, ff_zip)
    ff_extract = tmp / "ffmpeg_extract"
    extract_zip(ff_zip, ff_extract)
    ff_target = rt / "ffmpeg"
    if ff_target.exists():
        shutil.rmtree(ff_target)
    shutil.copytree(ff_extract / FFMPEG_INNER, ff_target, dirs_exist_ok=True)

    download_file(YTDLP_URL, rt / "yt-dlp.exe")

    slim_runtime(rt)

    import shutil

    shutil.rmtree(tmp, ignore_errors=True)
    print("[ OK ] 运行库已就绪:", rt)


def ensure_runtime() -> Path:
    rt = runtime_dir()
    yt = find_exe("yt-dlp.exe", [rt])
    node = find_exe("node.exe", [rt / "node", rt])
    ffmpeg = find_exe("ffmpeg.exe", [rt / "ffmpeg" / "bin", rt])
    if yt and node and ffmpeg:
        return rt
    bootstrap_runtime()
    return rt


def tool_paths() -> dict[str, Path]:
    rt = ensure_runtime()
    bb = bbdown_root()
    path_dirs = [rt, rt / "node", rt / "ffmpeg" / "bin", bb]

    yt_dlp = find_exe("yt-dlp.exe", path_dirs)
    ffmpeg = find_exe("ffmpeg.exe", path_dirs)
    node = find_exe("node.exe", path_dirs)
    bbdown = find_exe("BBDown.exe", [bb])

    missing = [k for k, v in {
        "yt-dlp": yt_dlp,
        "ffmpeg": ffmpeg,
        "node": node,
    }.items() if v is None]
    if missing:
        raise RuntimeError("运行库不完整，缺少: " + ", ".join(missing))

    return {
        "yt-dlp": yt_dlp,  # type: ignore
        "ffmpeg": ffmpeg,  # type: ignore
        "node": node,  # type: ignore
        "bbdown": bbdown,  # type: ignore[return-value]
    }


def run(cmd: list[str], *, cwd: Path | None = None) -> None:
    print("[CMD]", " ".join(f'"{c}"' if " " in c else c for c in cmd))
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None)
    if proc.returncode != 0:
        raise RuntimeError(f"命令失败 (exit {proc.returncode})")


def platform_of(url: str) -> str:
    u = url.strip()
    if re.search(r"(youtube\.com|youtu\.be)", u, re.I):
        return "youtube"
    if re.search(r"(bilibili\.com|b23\.tv)", u, re.I):
        return "bilibili"
    return "unknown"


def read_url_file(path: Path) -> list[str]:
    if not path.is_file():
        raise FileNotFoundError(f"链接文件不存在: {path}")
    urls: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            urls.append(s)
    return urls


def ensure_bbdown(tools: dict[str, Path | None]) -> Path:
    if tools.get("bbdown"):
        return tools["bbdown"]  # type: ignore[return-value]

    print("[INFO] 首次使用 B 站，正在下载 BBDown...")
    root = bbdown_root()
    zip_path = root / "BBDown.zip"

    with urllib.request.urlopen(GITHUB_BBDOWN_API, timeout=60) as resp:
        release = json.loads(resp.read().decode("utf-8"))
    assets = release.get("assets", [])
    asset = next((a for a in assets if re.search(r"win-x64.*\.zip$", a["name"], re.I)), None)
    if asset is None:
        asset = next((a for a in assets if re.search(r"win.*\.zip$", a["name"], re.I)), None)
    if asset is None:
        raise RuntimeError("无法从 GitHub 获取 BBDown 安装包")

    download_file(asset["browser_download_url"], zip_path)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(root)
    zip_path.unlink(missing_ok=True)

    bb = find_exe("BBDown.exe", [root])
    if bb is None:
        raise RuntimeError("BBDown 解压后未找到 BBDown.exe")
    tools["bbdown"] = bb
    return bb


def show_bilibili_login_popup(qrcode: Path, bbdown_dir: Path) -> None:
    import tkinter as tk

    root = tk.Tk()
    root.title("B站登录 - 高清视频下载")
    root.resizable(False, False)
    root.attributes("-topmost", True)

    tk.Label(
        root,
        text="下载 B 站高清视频需要登录\n请用 B 站 App 扫描下方二维码",
        font=("Microsoft YaHei UI", 11),
        justify="center",
    ).pack(padx=16, pady=(14, 8))

    if qrcode.is_file():
        try:
            photo = tk.PhotoImage(file=str(qrcode))
            label = tk.Label(root, image=photo)
            label.image = photo  # type: ignore[attr-defined]
            label.pack(padx=12, pady=4)
        except tk.TclError:
            os.startfile(qrcode)
            tk.Label(root, text="已用系统默认程序打开二维码图片", font=("Microsoft YaHei UI", 9)).pack(pady=4)
    else:
        tk.Label(root, text="正在生成二维码，请稍候...", font=("Microsoft YaHei UI", 9)).pack(pady=8)

    status = tk.StringVar(value="等待扫码...")
    tk.Label(root, textvariable=status, font=("Microsoft YaHei UI", 10), fg="#0066cc").pack(pady=(4, 12))

    def refresh_qr() -> None:
        if qrcode.is_file() and not getattr(refresh_qr, "shown", False):
            refresh_qr.shown = True  # type: ignore[attr-defined]
            try:
                os.startfile(qrcode)
            except OSError:
                pass
        root.after(400, tick)

    def tick() -> None:
        if (bbdown_dir / "BBDown.data").is_file():
            status.set("登录成功，即将开始下载...")
            root.after(600, root.destroy)
            return
        if qrcode.is_file() and not getattr(tick, "img_set", False):
            tick.img_set = True  # type: ignore[attr-defined]
            try:
                photo = tk.PhotoImage(file=str(qrcode))
                if "qr_label" not in root.__dict__:
                    lbl = tk.Label(root, image=photo)
                    lbl.image = photo  # type: ignore[attr-defined]
                    lbl.pack(padx=12, pady=4)
                    root.qr_label = lbl  # type: ignore[attr-defined]
            except tk.TclError:
                pass
        root.after(500, tick)

    tick()
    root.mainloop()


def bilibili_login(bbdown: Path) -> None:
    print("[INFO] 正在启动 B 站扫码登录（将自动弹窗）...")
    qrcode = bbdown.parent / "qrcode.png"
    if qrcode.is_file():
        qrcode.unlink()

    err: list[str] = []

    def login_worker() -> None:
        try:
            proc = subprocess.run([str(bbdown), "login"], cwd=bbdown.parent)
            if proc.returncode != 0:
                err.append(f"exit {proc.returncode}")
        except Exception as exc:  # noqa: BLE001
            err.append(str(exc))

    worker = threading.Thread(target=login_worker, daemon=True)
    worker.start()

    for _ in range(60):
        if qrcode.is_file():
            break
        time.sleep(0.25)

    show_bilibili_login_popup(qrcode, bbdown.parent)
    worker.join(timeout=30)

    if not (bbdown.parent / "BBDown.data").is_file():
        detail = err[0] if err else "未检测到登录状态"
        raise RuntimeError(f"登录未完成: {detail}")


def ensure_bilibili_login(tools: dict[str, Path | None]) -> Path:
    bb = ensure_bbdown(tools)
    if not (bb.parent / "BBDown.data").is_file():
        print("[INFO] 检测到 B 站链接，高清画质需要登录。")
        bilibili_login(bb)
    return bb


def download_ytdlp(urls: list[str], out_dir: Path, tools: dict[str, Path]) -> None:
    template = str(out_dir / "%(extractor)s_%(id)s_%(title).100s.%(ext)s")
    cmd = [
        str(tools["yt-dlp"]),
        "--no-playlist",
        "--js-runtimes",
        f"node:{tools['node']}",
        "-f",
        "bestvideo[height<=1080]+bestaudio/best",
        "--merge-output-format",
        "mp4",
        "--ffmpeg-location",
        str(tools["ffmpeg"].parent),
        "-o",
        template,
        *urls,
    ]
    print(f"[INFO] yt-dlp 通用下载中 ({len(urls)} 个)...")
    run(cmd)


def download_bilibili(urls: list[str], out_dir: Path, tools: dict[str, Path]) -> None:
    bb = ensure_bilibili_login(tools)
    for url in urls:
        print(f"[INFO] Bilibili 下载中: {url}")
        cmd = [
            str(bb),
            url,
            "--work-dir",
            str(out_dir),
            "-q",
            "1080P 高帧率, 1080P 高码率, 1080P 高清, 720P 高清",
            "-e",
            "avc,hevc,av1",
            "--force-http",
            "--ffmpeg-path",
            str(tools["ffmpeg"]),
        ]
        run(cmd)


def show_summary(out_dir: Path) -> None:
    print()
    print("[ OK ] 全部任务完成。")
    print(f"[INFO] 输出目录: {out_dir}")
    files = sorted(
        (f for f in out_dir.iterdir() if f.is_file() and not f.name.endswith(".part")),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    for f in files[:20]:
        mb = f.stat().st_size / (1024 * 1024)
        print(f"  - {f.name} ({mb:.2f} MB)")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog=APP_NAME,
        description="一键下载视频（通用模式：yt-dlp 支持的大部分网站；B 站走 BBDown）",
    )
    p.add_argument("urls", nargs="*", help="视频链接，可多个")
    p.add_argument("-f", "--file", dest="url_file", help="从文本文件批量读取链接")
    p.add_argument("-o", "--output", dest="output", help="自定义输出目录")
    p.add_argument("--login", action="store_true", help="手动触发 B 站扫码登录")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        tools = tool_paths()
    except RuntimeError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1

    out_dir = Path(args.output) if args.output else output_root()
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.login:
        bb = ensure_bbdown(tools)
        bilibili_login(bb)
        if not args.urls and not args.url_file:
            return 0

    all_urls: list[str] = []
    if args.url_file:
        all_urls.extend(read_url_file(Path(args.url_file)))
    all_urls.extend(u.strip() for u in args.urls if u.strip())

    seen: set[str] = set()
    unique_urls: list[str] = []
    for u in all_urls:
        if u not in seen:
            seen.add(u)
            unique_urls.append(u)

    if not unique_urls:
        build_parser().print_help()
        print("\n示例:")
        print(f'  {APP_NAME}.exe "https://www.youtube.com/watch?v=xxx"')
        print(f'  {APP_NAME}.exe "https://v.douyin.com/xxx"')
        print(f"  {APP_NAME}.exe --login")
        print(f"  {APP_NAME}.exe -f urls.txt")
        print(f"\n视频默认保存: {output_root()}")
        return 1

    ytdlp_urls: list[str] = []
    bilibili: list[str] = []
    for u in unique_urls:
        if platform_of(u) == "bilibili":
            bilibili.append(u)
        else:
            ytdlp_urls.append(u)

    print(f"[INFO] 输出目录: {out_dir}")
    if ytdlp_urls:
        download_ytdlp(ytdlp_urls, out_dir, tools)
    if bilibili:
        download_bilibili(bilibili, out_dir, tools)

    show_summary(out_dir)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        raise SystemExit(1)
