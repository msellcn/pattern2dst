from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from PIL import Image, ImageOps

if TYPE_CHECKING:
    from libs.config.settings import Settings


class LocalRMBGBackend:
    def __init__(self, model_id: str, device: str | None = None, input_size: int = 1024) -> None:
        self.model_id = model_id
        self.device = device
        self.input_size = input_size
        self._model = None
        self._transform = None
        self._runtime_device = None

    def _load_model(self) -> None:
        if self._model is not None:
            return

        try:
            import torch
            from torchvision import transforms
            from transformers import AutoModelForImageSegmentation
            from transformers.modeling_utils import PreTrainedModel
        except ImportError as exc:  # pragma: no cover - depends on local deployment
            raise RuntimeError(
                "Local RMBG backend requires torch, torchvision, and transformers. "
                "Install the local RMBG dependencies before enabling PREPROCESSING_RMBG_BACKEND=local_bria."
            ) from exc

        runtime_device = self.device or ("cuda" if torch.cuda.is_available() else "cpu")

        original_linspace = torch.linspace
        original_mark_tied = getattr(PreTrainedModel, "mark_tied_weights_as_initialized", None)

        def patched_linspace(*args, **kwargs):
            kwargs.pop("device", None)
            return original_linspace(*args, device="cpu", **kwargs)

        def patched_mark_tied(self):
            if not hasattr(self, "all_tied_weights_keys"):
                tied_keys = getattr(self, "_tied_weights_keys", None)
                self.all_tied_weights_keys = tied_keys if tied_keys is not None else {}
            return original_mark_tied(self)

        torch.linspace = patched_linspace
        if original_mark_tied is not None:
            PreTrainedModel.mark_tied_weights_as_initialized = patched_mark_tied

        try:
            model = AutoModelForImageSegmentation.from_pretrained(
                self.model_id,
                trust_remote_code=True,
            )
        finally:
            torch.linspace = original_linspace
            if original_mark_tied is not None:
                PreTrainedModel.mark_tied_weights_as_initialized = original_mark_tied

        model.to(runtime_device)
        model.eval()

        self._model = model
        self._runtime_device = runtime_device
        self._transform = transforms.Compose(
            [
                transforms.Resize((self.input_size, self.input_size)),
                transforms.ToTensor(),
                transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
            ]
        )

    def process(self, image: Image.Image) -> tuple[Image.Image, Image.Image]:
        self._load_model()

        import torch

        # Callers already pass normalized PIL images; applying EXIF twice can rotate them again.
        rgb = image.convert("RGB")
        original_size = rgb.size
        input_tensor = self._transform(rgb).unsqueeze(0).to(self._runtime_device)

        with torch.no_grad():
            output = self._model(input_tensor)[-1].sigmoid().cpu()

        mask = output[0].squeeze().numpy()
        mask = np.clip(mask * 255.0, 0, 255).astype(np.uint8)
        mask_img = Image.fromarray(mask, mode="L").resize(original_size, Image.LANCZOS)

        rgba = rgb.copy()
        rgba.putalpha(mask_img)
        return rgba, mask_img


@lru_cache(maxsize=4)
def _cached_local_backend(model_id: str, device: str | None, input_size: int) -> LocalRMBGBackend:
    return LocalRMBGBackend(model_id=model_id, device=device, input_size=input_size)


def run_live_rmbg(source_rgb: Image.Image, settings: "Settings") -> tuple[Image.Image, Image.Image]:
    backend_name = settings.preprocessing_rmbg_backend
    if backend_name != "local_bria":
        raise RuntimeError(f"Unsupported live RMBG backend: {backend_name}")

    backend = _cached_local_backend(
        settings.preprocessing_rmbg_model_id,
        settings.preprocessing_rmbg_device,
        settings.preprocessing_rmbg_input_size,
    )
    return backend.process(source_rgb)


def supports_live_rmbg(settings: "Settings") -> bool:
    return settings.preprocessing_rmbg_backend == "local_bria"


def should_use_existing_only(settings: "Settings") -> bool:
    return settings.preprocessing_rmbg_backend == "existing_only"
