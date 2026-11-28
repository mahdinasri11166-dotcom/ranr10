# -*- coding: utf-8 -*-
"""RAM-aware load defaults + quant tips for Elf Ranr."""
from __future__ import annotations


def estimate_ram_gb() -> float:
    try:
        import psutil
        return float(psutil.virtual_memory().total) / (1024 ** 3)
    except Exception:
        try:
            import os
            pages = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
            return pages / (1024 ** 3)
        except Exception:
            return 8.0


def recommended_load_params(legacy: bool = False) -> dict:
    ram = estimate_ram_gb()
    if legacy:
        return {
            "n_ctx": 1024 if ram < 6 else 2048,
            "n_gpu_layers": 0,
            "n_batch": 128,
            "n_threads": 2 if ram < 4 else 4,
            "ram_gb": round(ram, 1),
            "preset": "win7-safe",
            "quant_tip": recommend_quant(ram, legacy=True),
        }
    if ram <= 4:
        return {
            "n_ctx": 1024, "n_gpu_layers": 0, "n_batch": 128, "n_threads": 2,
            "ram_gb": round(ram, 1), "preset": "low-ram",
            "quant_tip": recommend_quant(ram),
        }
    if ram <= 8:
        return {
            "n_ctx": 2048, "n_gpu_layers": 0, "n_batch": 256, "n_threads": 4,
            "ram_gb": round(ram, 1), "preset": "mid-ram",
            "quant_tip": recommend_quant(ram),
        }
    return {
        "n_ctx": 4096, "n_gpu_layers": 0, "n_batch": 512, "n_threads": 6,
        "ram_gb": round(ram, 1), "preset": "high-ram",
        "quant_tip": recommend_quant(ram),
    }


def recommend_quant(ram_gb: float | None = None, legacy: bool = False) -> dict:
    """Suggest GGUF quant level and max model size band for this RAM."""
    ram = float(ram_gb if ram_gb is not None else estimate_ram_gb())
    if legacy or ram < 5:
        return {
            "quant": "Q3_K_M یا Q4_K_S",
            "prefer": "Q4_K_M",
            "max_params": "1B–3B",
            "note": "روی RAM کم / Win7 مدل زیر ۳B و quant سبک پایدارتر است.",
        }
    if ram < 8:
        return {
            "quant": "Q4_K_M",
            "prefer": "Q4_K_M",
            "max_params": "3B–7B",
            "note": "Q5 فقط اگر RAM آزاد زیاد دارید.",
        }
    if ram < 16:
        return {
            "quant": "Q4_K_M یا Q5_K_M",
            "prefer": "Q5_K_M",
            "max_params": "7B–13B",
            "note": "برای ۷B معمولاً Q4/Q5 کافی است.",
        }
    return {
        "quant": "Q5_K_M یا Q6_K",
        "prefer": "Q5_K_M",
        "max_params": "13B+",
        "note": "مدل‌های بزرگ‌تر به VRAM/RAM آزاد بیشتری نیاز دارند.",
    }


def quant_advice_text(legacy: bool = False) -> str:
    r = recommend_quant(legacy=legacy)
    ram = estimate_ram_gb()
    return (
        f"RAM≈{ram:.1f}GB → quant پیشنهادی: {r['prefer']} ({r['quant']})\n"
        f"بازه پارامتر: {r['max_params']}\n{r['note']}"
    )
