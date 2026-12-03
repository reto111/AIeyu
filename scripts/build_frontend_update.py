"""Package the student frontend only, without database or configuration changes."""
import hashlib
import json
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "apps/student_web/static"


def main():
    stamp = datetime.now(timezone(timedelta(hours=8))).strftime("%Y%m%d_%H%M%S")
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    target = output / f"AIeyu_frontend_update_{stamp}.zip"
    # Explicit allowlist: accidental files in the static directory never ship.
    names = ["index.html", "styles.css", "student-refinement.css", "app.js",
             "login.html", "register.html", "auth.js"]
    payload = {f"apps/student_web/static/{name}": (STATIC / name).read_bytes() for name in names}
    manifest = {name: hashlib.sha256(body).hexdigest() for name, body in payload.items()}
    instructions = """# AIeyu 学生端前端更新包

适用于已经运行 AIeyu 学生端的服务器，不是首次安装包。
包含最新学习/练习视觉调整、答题导航、漏题定位，以及四个导航入口去除俄文副标题。
本包仅覆盖 apps/student_web/static 下的7个静态文件；无需安装依赖或数据库迁移。
不含 .env、数据库、账号、学习记录或内容补丁。请保留服务器现有配置和数据库。

## Windows 服务器上传步骤

1. 上传 ZIP 到服务器，先解压到临时目录。
2. 在服务器原项目目录中备份旧前端（PowerShell）：

```powershell
$frontendBackup = 'frontend_before_' + (Get-Date -Format 'yyyyMMdd_HHmmss') + '.zip'
Compress-Archive -LiteralPath .\\apps\\student_web\\static -DestinationPath $frontendBackup
```

3. 建议短暂停止现有服务，避免覆盖过程中加载到一半新一半旧的文件。
4. 将解压目录内的 apps 文件夹复制到服务器原项目根目录，合并文件夹并覆盖同名文件。
   最终路径必须是 原项目目录/apps/student_web/static/index.html，不要多套一层目录。
5. 按原来的启动方式恢复服务；无需执行 update_release.py、内容补丁或数据库初始化脚本。
6. 浏览器 Ctrl+F5 强制刷新。确认四个导航仅有中文，生成练习后可跳题、定位漏题、展开设置。
   用测试账号检查选择答案、提交批改和查看结果。真实模型解析需在服务器按原配置验收。

## 回退

停止服务，将先前备份 ZIP 中的 static 文件夹恢复到 apps/student_web/，然后按原方式启动。

## 本地验证范围

17项相关 Python 回归通过；Edge 1440/768/390/320宽度无横向溢出及页面脚本错误。
批改成功/失败的浏览器检查使用模拟响应，无新增收费模型调用；未验证服务器当前环境。
MANIFEST_FRONTEND.json 记录7个静态文件的SHA-256，打包后逐项比较源文件并检查ZIP完整性。
"""
    payload["README_FRONTEND_UPDATE.md"] = instructions.encode("utf-8")
    payload["MANIFEST_FRONTEND.json"] = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, body in payload.items():
            archive.writestr(name, body)
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        assert set(archive.namelist()) == set(payload)
        for name, body in payload.items():
            assert archive.read(name) == body, name
    checksum = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".zip.sha256").write_text(f"{checksum}  {target.name}\n", encoding="utf-8")
    print(json.dumps({"package": str(target), "bytes": target.stat().st_size,
                      "static_files": len(names), "sha256": checksum, "verified": True}, ensure_ascii=False))


if __name__ == "__main__":
    main()
