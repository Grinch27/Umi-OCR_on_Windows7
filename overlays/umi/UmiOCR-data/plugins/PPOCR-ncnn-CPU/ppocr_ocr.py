# Win7 system updates, target CPU timing, and peak RAM remain to be verified.
# Test Unicode paths, both medium weights, pipe recovery, and offline shutdown.
# Protocol and model settings are based on KK Du's MIT-licensed ncnn plugin.

import atexit
import base64
import json
import os
from pathlib import Path
import tempfile

from native_ocr_pipe import NativeOcrPipe


class Api:
    def __init__(self, global_options):
        self.directory = Path(__file__).resolve().parent
        name = "ppocr_ocr_cpu.exe" if os.name == "nt" else "ppocr_ocr_cpu"
        self.executable = self.directory / name
        self.threads = int(global_options.get("num_threads", 2))
        self.pipe = None
        self.config_path = None
        self.config = None

    def start(self, options):
        config = {
            "save": False,
            "det": {
                "infer_threads": self.threads,
                "model_path": "models/PP_OCRv6_medium_det",
                "padding": 0,
                "max_side_len": int(options.get("max_side_len", 2880)),
                "box_thres": float(options.get("det_thres", 0.45)),
                "bitmap_thres": 0.2,
                "unclip_ratio": float(options.get("unclip_ratio", 1.4)),
                "fp16": False,
                "use_vulkan": False,
                "gpu_device_index": -1,
            },
            "cls": {
                "infer_threads": 1,
                "reco_threads": self.threads,
                "model_path": "models/PP_LCNet_x0_25_textline_ori",
                "enable": options.get("enable_cls", True),
                "most_angle": False,
                "fp16": False,
                "use_vulkan": False,
                "gpu_device_index": -1,
            },
            "rec": {
                "infer_threads": 1,
                "reco_threads": self.threads,
                "model_path": "models/PP_OCRv6_medium_rec",
                "keys_path": "models/ppocr_keys_v6.txt",
                "fp16": False,
                "use_vulkan": False,
                "gpu_device_index": -1,
            },
        }
        if self.pipe and self.pipe.alive and self.config == config:
            return ""
        self.stop()
        try:
            self._check_models(config)
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=str(self.directory),
                prefix="ncnn-", suffix=".json", delete=False,
            ) as config_file:
                self.config_path = Path(config_file.name)
                json.dump(config, config_file)
            # The v1.2 engine takes a narrow command-line path on Windows.
            # Keep the ASCII basename and model paths relative to its cwd.
            self.pipe = NativeOcrPipe(
                [str(self.executable), "-m", "pipe", "-c", self.config_path.name],
                self.directory, (200, 300, 400, 500), "OCR init completed.",
            )
            self.config = config
            atexit.register(self.stop)
        except (OSError, RuntimeError) as error:
            self.stop()
            return f"[Error] PP-OCRv6 medium 启动失败：{error}"
        return ""

    def _check_models(self, config):
        required = [self.executable, self.directory / config["rec"]["keys_path"]]
        for stage in ("det", "rec", "cls"):
            if stage == "cls" and not config[stage]["enable"]:
                continue
            stem = self.directory / config[stage]["model_path"]
            required.extend(stem.with_suffix(ext) for ext in (".param", ".bin"))
        for path in required:
            if not path.is_file() or path.stat().st_size == 0:
                raise FileNotFoundError(path.name)

    def stop(self):
        atexit.unregister(self.stop)
        if self.pipe is not None:
            self.pipe.close()
            self.pipe = None
        if self.config_path is not None:
            self.config_path.unlink(missing_ok=True)
            self.config_path = None
        self.config = None

    def runPath(self, image_path):
        try:
            return self.runBytes(Path(image_path).read_bytes())
        except OSError as error:
            return {"code": 102, "data": f"[Error] 读图失败：{error}"}

    def runBytes(self, image_bytes):
        return self.runBase64(base64.b64encode(image_bytes).decode("ascii"))

    def runBase64(self, image_base64):
        try:
            if self.pipe is None:
                raise OSError("尚未启动")
            result = self.pipe.exchange({"img_base64": image_base64})
        except OSError as error:
            self.stop()
            return {"code": 102, "data": f"[Error] PP-OCRv6 medium：{error}"}
        if result["code"] == 200:
            blocks = [block for block in result.get("data", []) if block.get("text")]
            return {"code": 100, "data": blocks} if blocks else {"code": 101, "data": ""}
        if result["code"] == 300:
            return {"code": 101, "data": ""}
        message = result.get("error") or result.get("message") or "引擎返回错误"
        return {"code": 102, "data": f"[Error] PP-OCRv6 medium：{message}"}
