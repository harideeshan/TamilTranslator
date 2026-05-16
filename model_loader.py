import os


def patch_torch_for_ocr_tamil():
    import torch

    # ocr_tamil expects torch.serialization.add_safe_globals, which is missing
    # in some PyTorch 2.2 builds.
    if not hasattr(torch.serialization, "add_safe_globals"):
        print("PATCH: Injecting dummy add_safe_globals for compatibility.")

        def dummy_add_safe_globals(*args, **kwargs):
            pass

        torch.serialization.add_safe_globals = dummy_add_safe_globals

def get_whisper_model(model_size="base"):
    from faster_whisper import WhisperModel

    print("Loading Whisper Model via model_loader...")
    return WhisperModel(model_size, device="cpu", compute_type="int8", download_root="./ai_models")

def get_tamil_ocr():
    patch_torch_for_ocr_tamil()
    from ocr_tamil.ocr import OCR as TamilOCR

    print("Loading Tamil OCR via model_loader...")
    # The patch above ensures this doesn't crash on 'add_safe_globals'
    return TamilOCR(detect=True)

def get_easyocr_reader():
    import easyocr

    print("Loading EasyOCR via model_loader...")
    return easyocr.Reader(['en', 'hi'], gpu=False, model_storage_directory="./ai_models")
