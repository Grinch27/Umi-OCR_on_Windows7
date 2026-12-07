# Target-machine thread throughput and high-DPI memory use remain to be measured.
# Both detector and recognizer are fixed to medium. Verify model loads and defaults.

globalOptions = {
    "title": "PP-OCRv6 medium（ncnn CPU）",
    "type": "group",
    "num_threads": {
        "title": "CPU 线程数",
        "optionsList": [[1, "1"], [2, "2"], [4, "4"]],
        "default": 2,
    },
}

localOptions = {
    "title": "文字识别（PP-OCRv6 medium）",
    "type": "group",
    "max_side_len": {
        "title": "检测最长边上限",
        "optionsList": [[2880, "2880"], [4320, "4320"]],
        "default": 2880,
    },
    "det_thres": {
        "title": "检测阈值",
        "default": 0.45,
        "min": 0.1,
        "max": 1.0,
        "isInt": False,
    },
    "unclip_ratio": {
        "title": "检测框扩张比",
        "default": 1.4,
        "min": 1.0,
        "max": 3.0,
        "isInt": False,
    },
    "enable_cls": {"title": "文本行方向纠正", "default": True},
}
