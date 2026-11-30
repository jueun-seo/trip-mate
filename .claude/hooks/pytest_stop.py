"""Stop 훅: 끝내기 전에 backend/에서 uv run pytest -q를 돌린다.

- 통과하면 그대로 끝낸다.
- 실패하면 exit 2로 끝내지 못하게 하고, 실패 내용을 Claude에게 돌려준다.
- 직전과 같은 실패(실패한 테스트 목록이 같음)가 또 나오면 더 막지 않고 끝낸다.
"""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"

try:
    data = json.load(sys.stdin)
except Exception:
    data = {}
session = re.sub(r"[^\w-]", "_", str(data.get("session_id", "default")))
state = Path(tempfile.gettempdir()) / f"trip-mate-pytest-stop-{session}.txt"

try:
    proc = subprocess.run(
        ["uv", "run", "pytest", "-q"],
        cwd=BACKEND,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=240,
    )
except Exception as e:
    # pytest를 돌릴 수 없으면 막지 않는다 (무한 반복 방지)
    print(f"pytest 훅 실행 실패: {e}", file=sys.stderr)
    sys.exit(0)

if proc.returncode == 0:
    state.unlink(missing_ok=True)
    sys.exit(0)

output = (proc.stdout or "") + (proc.stderr or "")
# 시간 등 매번 달라지는 부분을 빼고, 실패한 테스트 줄로 "같은 실패"인지 판단한다
fails = [l for l in output.splitlines() if l.startswith(("FAILED", "ERROR"))]
key = "\n".join(fails) if fails else re.sub(r"in [\d.]+s.*", "", output)
digest = hashlib.sha256(key.encode("utf-8")).hexdigest()

if state.exists() and state.read_text() == digest:
    print("같은 pytest 실패가 반복되어 더 막지 않고 끝냅니다.", file=sys.stderr)
    sys.exit(0)

state.write_text(digest)
tail = "\n".join(output.splitlines()[-60:])
print(
    "backend/에서 uv run pytest -q가 실패했습니다. 아래 실패를 고친 뒤 끝내세요.\n\n" + tail,
    file=sys.stderr,
)
sys.exit(2)
