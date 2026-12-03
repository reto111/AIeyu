"""Build the existing-server student release from an explicit runtime allowlist."""
import hashlib
import json
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE_FILES = [
    *(f"apps/student_web/static/{name}" for name in (
        "app.js", "auth.js", "index.html", "login.html", "register.html",
        "styles.css", "student-refinement.css",
    )),
    "scripts/serve_student_app.py",
    "scripts/adaptive_profile.py",
    "scripts/vocabulary_learning.py",
    "scripts/content_patch.py",
    "prompts/tutoring/tem8_wrong_question_tutor.md",
    "requirements-web.txt",
    "database/content_patches/exam_transcription_20261127.json",
]

INSTRUCTIONS = r"""# AIeyu 学生端与题库更新

适用于已有 AIeyu 的服务器。包含最新学生端运行文件和 17 道真题的 21 项转录修正（8 题干、6 选项、7 个所给参考答案的录入字母）。专四 2018 年第 54 题继续暂缓。补丁保留题目审批状态和既有判分记录。新作答按修正后的题库判分，回看旧题时显示当前题面和参考答案。

1. 停止原服务，上传 ZIP 并将包内文件解压覆盖到原项目根目录。保留原有 .env 和 database/russian_ai_tutor.sqlite。ZIP 内只有定向补丁，没有整库。
2. 在服务器项目根目录（能看到 scripts 和 database 的目录）用原 Python 环境预览：

```powershell
python -X utf8 -B .\scripts\content_patch.py --manifest .\database\content_patches\exam_transcription_20261127.json
```

3. 看到 `preview_ready` 且 `conflicts` 为空后执行。脚本会在 `database/content_update_reports/` 先生成 SQLite 一致性备份，再事务写入。出现冲突时整批不会写入，保留报告以便核对。

```powershell
python -X utf8 -B .\scripts\content_patch.py --manifest .\database\content_patches\exam_transcription_20261127.json --apply
```

4. 看到 `applied` 后按原方式启动服务，浏览器 Ctrl+F5。若直接使用 Python 且原端口是 8765：

```powershell
python -X utf8 -B .\scripts\serve_student_app.py --host 0.0.0.0 --port 8765
```

复查原账号、历史记录及练习入口。此包没有旧版词库导入或历史补丁，无需初始化数据库。
"""


def main():
    payload = {name: (ROOT / name).read_bytes() for name in RELEASE_FILES}
    payload["README_SERVER_UPDATE.md"] = INSTRUCTIONS.encode("utf-8")
    manifest = {name: hashlib.sha256(body).hexdigest() for name, body in payload.items()}
    payload["MANIFEST_SHA256.json"] = json.dumps(manifest, indent=2).encode("utf-8")
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    stamp = datetime.now(timezone(timedelta(hours=8))).strftime("%Y%m%d_%H%M%S")
    target = output / f"AIeyu_server_update_{stamp}.zip"
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED) as archive:
        for name, body in payload.items():
            archive.writestr(name, body)
    with zipfile.ZipFile(target) as archive:
        if archive.testzip() or archive.namelist() != list(payload):
            raise ValueError("ZIP verification failed")
        for name, body in payload.items():
            if archive.read(name) != body:
                raise ValueError(f"ZIP content differs: {name}")
    checksum = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".zip.sha256").write_text(f"{checksum}  {target.name}\n", encoding="ascii")
    print(json.dumps({"package": str(target), "files": len(payload), "sha256": checksum}))


if __name__ == "__main__":
    main()
