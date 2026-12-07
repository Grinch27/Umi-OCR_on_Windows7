from . import ppocr_ocr
from . import ppocr_ocr_config

PluginInfo = {
    "group": "ocr",
    "global_options": ppocr_ocr_config.globalOptions,
    "local_options": ppocr_ocr_config.localOptions,
    "api_class": ppocr_ocr.Api,
}
