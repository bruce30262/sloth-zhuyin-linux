"""Run as an ordinary user in a disposable, offline Ubuntu test container."""
import configparser
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shlex
import socket
import subprocess
import tempfile
import time

unit = configparser.ConfigParser(interpolation=None)
service = Path("/usr/lib/systemd/user/slothd.service")
assert Path("/etc/systemd/user/default.target.wants/slothd.service").samefile(service)
unit.read_string(service.read_text().replace("\\\n", " "))
command = shlex.split(unit["Service"]["ExecStart"])
# Verify the actual model and dictionary payload, including the association
# table that is consumed by the frontend rather than the decoder.
data = Path("/usr/share/sloth")
lock = json.loads(Path("/usr/share/doc/fcitx5-sloth/dependencies.lock").read_text())
for name, item in (lock["repository"] | lock["downloads"]).items():
    if name == "llama.tar.gz":
        continue
    base = data / "models" if name.endswith(".gguf") else data
    with (base / Path(name).name).open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == item["sha256"], name

ctypes.CDLL("/usr/lib/x86_64-linux-gnu/fcitx5/libsloth.so")
assert b"fcitx-sloth" in Path("/usr/share/icons/hicolor/icon-theme.cache").read_bytes()
assert Path("/usr/share/locale/zh_TW/LC_MESSAGES/fcitx5-sloth.mo").is_file()


def request(payload):
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(10)
        client.connect(str(endpoint))
        client.sendall(json.dumps(payload, ensure_ascii=False).encode() + b"\n")
        reply = json.loads(client.makefile().readline())
        print(payload, reply)
        return reply


with tempfile.TemporaryDirectory() as runtime:
    endpoint = Path(runtime) / "slothd.sock"
    proc = subprocess.Popen(command, env=dict(os.environ, XDG_RUNTIME_DIR=runtime))
    try:
        for _ in range(200):
            if endpoint.exists() or proc.poll() is not None:
                break
            time.sleep(0.05)
        assert endpoint.exists(), "Decoder did not start"
        for syllables, text in [(["ㄋㄧˇ", "ㄏㄠˇ"], "你好"), (["ㄊㄞˊ", "ㄨㄢ"], "台灣")]:
            assert request({"syllables": syllables, "n": 1})["sentences"][0] == text
        assert request({"predict": "我喜歡", "n": 5})["words"]
    finally:
        proc.terminate()
        proc.wait(timeout=10)

    # Containers have no login manager. Exercise the unit's cleanup command
    # with the same private runtime directory that was used by the daemon.
    cleanup = shlex.split(unit["Service"]["ExecStopPost"].replace("%t", runtime))
    subprocess.run(cleanup, check=True)
    assert not endpoint.exists(), "Socket survived ExecStopPost"
    subprocess.run(cleanup, check=True)  # the socket may already be absent
