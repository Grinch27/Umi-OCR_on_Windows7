# Verify Windows 7 process creation and exit on the target machine.
# Keep one child per active engine and bound failure waits with the same pipe protocol.
# Tests should cover startup failure, EOF, malformed input, reuse, and shutdown.

import atexit
from collections import deque
import json
import queue
import subprocess
import threading


class NativeOcrPipe:
    def __init__(self, argv, cwd, codes, ready_banner=None):
        self.requests = queue.Queue()
        self.responses = queue.Queue()
        self.codes = codes
        self.recent = deque(maxlen=5)
        self.process = subprocess.Popen(
            argv, cwd=str(cwd), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        self.worker = threading.Thread(target=self._pump, args=(ready_banner,), daemon=True)
        atexit.register(self.close)
        try:
            self.worker.start()
            if ready_banner:
                self._response()
        except (OSError, RuntimeError):
            self.close()
            raise

    @property
    def alive(self):
        return self.process is not None and self.process.poll() is None

    def _pump(self, ready_banner):
        process = self.process
        try:
            if ready_banner:
                self._read(process, ready_banner)
                self.responses.put(None)
            while True:
                request = self.requests.get()
                if request is None:
                    return
                process.stdin.write(json.dumps(request).encode("utf-8") + b"\n")
                process.stdin.flush()
                self.responses.put(self._read(process))
        except (OSError, EOFError) as error:
            detail = "\n".join(self.recent)
            self.responses.put(OSError(f"{error}\n{detail}".strip()))

    def _read(self, process, ready_banner=None):
        for raw in process.stdout:
            line = raw.decode("utf-8", errors="replace").strip()
            if ready_banner and ready_banner in line:
                return None
            if not ready_banner and line.startswith("{"):
                try:
                    result = json.loads(line)
                except json.JSONDecodeError:
                    pass
                else:
                    if isinstance(result, dict) and isinstance(result.get("code"), int):
                        if self.codes is None or result["code"] in self.codes:
                            return result
            if line:
                self.recent.append(line[:400])
        raise EOFError("OCR 进程已退出")

    def _response(self):
        try:
            value = self.responses.get(timeout=180)
        except queue.Empty as error:
            raise OSError("OCR 进程等待超时（180 秒）") from error
        if isinstance(value, OSError):
            raise value
        return value

    def exchange(self, request):
        if not self.alive:
            raise OSError("OCR 进程未运行或已退出")
        self.requests.put(request)
        return self._response()

    def close(self):
        atexit.unregister(self.close)
        process, self.process = self.process, None
        if process is None:
            return
        self.requests.put(None)
        if process.poll() is None:
            try:
                process.terminate()
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=3)
            except ProcessLookupError:
                pass
        if self.worker.is_alive():
            self.worker.join(timeout=3)
        process.stdin.close()
        process.stdout.close()
