"""Kiosk UI scaling relative to a 1920×1200 (16:10) design reference."""

REF_W = 1920
REF_H = 1200
MARGIN_RATIO = 0.05
MIN_SCALE = 0.55
CARD_REF_WIDTH = 1113  # 1060 + ~5%
CARD_MAX_SCREEN_RATIO = 0.92  # не шире доступной области


def available_size(parent_w: int, parent_h: int) -> tuple[int, int, int, int]:
    """Return avail_w, avail_h, margin_x, margin_y."""
    margin_x = int(parent_w * MARGIN_RATIO)
    margin_y = int(parent_h * MARGIN_RATIO)
    return (
        parent_w - 2 * margin_x,
        parent_h - 2 * margin_y,
        margin_x,
        margin_y,
    )


def kiosk_scale(avail_w: int, avail_h: int) -> float:
    return min(avail_w / REF_W, avail_h / REF_H)


def scaled(px: float, scale: float, minimum: int = 1) -> int:
    return max(minimum, round(px * scale))
