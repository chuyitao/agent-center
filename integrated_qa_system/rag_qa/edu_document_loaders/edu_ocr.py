from typing import TYPE_CHECKING

def get_ocr(use_cuda: bool = True) -> "RapidOCR":
    """
    获取 RapidOCR 实例。
    优先使用 paddle 后端（GPU），不可用时回退到 onnxruntime（CPU）。
    """
    try:
        from rapidocr_paddle import RapidOCR
        ocr = RapidOCR(det_use_cuda=use_cuda, cls_use_cuda=use_cuda, rec_use_cuda=use_cuda)
    except ImportError:
        from rapidocr_onnxruntime import RapidOCR
        ocr = RapidOCR()
    return ocr
