"""Components are ordinary Manim mobjects, ready to position and animate."""
import numpy as np
from manim import (VGroup, Text, MathTex, Rectangle, RoundedRectangle, CubicBezier,
                   ManimColor, interpolate_color, RIGHT, UP, LEFT, DOWN)
from .theme import (CARD_BG, INK, RULE_LINE, MUTED, PAPER_BG, HEAD_PLUM, ACCENT_RED,
                    VALUE_GREEN, SANS_FONT, MONO_FONT, STAGE_X, STAGE_Y)


def _text(value, size, color=INK):
    value = str(value)
    return Text(value, font=MONO_FONT if value.isascii() else SANS_FONT,
                color=color, font_size=size)


def _fit(obj, w, h):
    return obj.scale(min(1, w/max(obj.width, 1e-9), h/max(obj.height, 1e-9)))


def _card(content, fill, stroke, dx, dy):
    box = RoundedRectangle(width=content.width+dx, height=content.height+dy,
                           corner_radius=0.10, color=stroke, stroke_width=1.1,
                           fill_color=fill, fill_opacity=1).move_to(content)
    return VGroup(box, content)


def make_token_pill(text, accent=INK, fill=CARD_BG, font_size=24):
    return _card(_fit(_text(text, font_size, accent), 12.6, 1), fill, accent, 0.38, 0.20)


def _cell(value, shade, color, w, h, numbers):
    fill = interpolate_color(ManimColor(CARD_BG), ManimColor(color), float(shade))
    box = Rectangle(width=w, height=h, fill_color=fill, fill_opacity=1,
                    stroke_color=PAPER_BG, stroke_width=1.3)
    if not numbers:
        return box
    rgb = np.array(fill.to_rgb())
    linear = np.where(rgb <= 0.04045, rgb/12.92, ((rgb+0.055)/1.055)**2.4)
    ink = PAPER_BG if linear @ [0.2126, 0.7152, 0.0722] < 0.19 else INK
    label = _fit(_text(f"{value:.2f}", 22, ink), w*0.83, h*0.50)
    return VGroup(box, label.move_to(box))


def _array(values, ndim):
    a = np.asarray(values, dtype=float)
    if a.ndim != ndim or not a.size or not np.all(np.isfinite(a)):
        raise ValueError("Expected a nonempty finite numeric array")
    return a


def _shades(a):
    lo, hi = min(0, a.min()), max(1, a.max())
    return (a-lo)/(hi-lo)


def make_vector_bar(values, color=INK, cell_w=0.28, cell_h=0.28, vertical=True,
                    show_numbers=False, label_tex=None):
    a = _array(values, 1)
    cells = VGroup(*[_cell(v, s, color, cell_w, cell_h, show_numbers)
                     for v, s in zip(a, _shades(a))]).arrange(DOWN if vertical else RIGHT, buff=0)
    if label_tex:
        cells = VGroup(cells, MathTex(label_tex, color=color, font_size=24).next_to(cells, UP))
    return _fit(cells, 13.1, 5.7)


def make_heatmap_matrix(matrix, row_labels, col_labels, cmap_color=ACCENT_RED,
                        cell_size=0.68, title_tex=None):
    a = _array(matrix, 2)
    if a.shape != (len(row_labels), len(col_labels)):
        raise ValueError("Label counts must match matrix dimensions")
    group = VGroup()
    s = _shades(a)
    for (i, j), value in np.ndenumerate(a):
        group.add(_cell(value, s[i,j], cmap_color, cell_size, cell_size, True)
                  .move_to((j*cell_size, -i*cell_size, 0)))
    for i, label in enumerate(row_labels):
        group.add(_fit(_text(label, 20, MUTED), 2.4, cell_size*0.65)
                  .next_to(group[i*a.shape[1]], LEFT, buff=0.16))
    for j, label in enumerate(col_labels):
        group.add(_fit(_text(label, 20, MUTED), cell_size*0.87, 0.5)
                  .next_to(group[j], UP, buff=0.16))
    if title_tex:
        group.add(MathTex(title_tex, font_size=28, color=INK).next_to(group, UP))
    return _fit(group.center(), 13.1, 5.7)


def make_attention_chord(start_pt, end_pt, weight, color=HEAD_PLUM, arc_height=1.2):
    a, b = np.asarray(start_pt, dtype=float), np.asarray(end_pt, dtype=float)
    lift = UP * arc_height * 4/3
    w = float(np.clip(weight, 0, 1))
    return CubicBezier(a, a+(b-a)/3+lift, b-(b-a)/3+lift, b).set_stroke(
        color, width=0.7+5*w, opacity=0.18+0.82*w)


def make_formula_card(tex_parts, color_map=None, font_size=38):
    """Map exact TeX parts or zero-based indices to colors."""
    parts = [tex_parts] if isinstance(tex_parts, str) else list(tex_parts)
    formula = MathTex(*parts, color=INK, font_size=font_size)
    for i, part in enumerate(parts):
        colors = color_map or {}
        if i in colors or part in colors:
            formula[i].set_color(colors[i] if i in colors else colors[part])
    return _card(_fit(formula, 12.5, 5.2), CARD_BG, RULE_LINE, 0.54, 0.36)


class ProbabilityBars(VGroup):
    """Change probabilities with chart.animate.set_probs(new_values)."""
    def set_probs(self, probs):
        p = _array(probs, 1)
        if len(p) != len(self) or min(p) < 0 or sum(p) <= 0:
            raise ValueError("Provide one nonnegative weight per label, with positive total")
        for (track, bar, _), fraction in zip(self, p/p.sum()):
            bar.stretch_to_fit_width(max(1e-8, track.width*fraction))
            bar.align_to(track, LEFT).set_fill(opacity=float(fraction > 0))
        return self


def make_prob_bars(labels, probs, color=VALUE_GREEN, width=3.8, height=2.2):
    chart = ProbabilityBars()
    if not labels or min(width, height) <= 0:
        raise ValueError("Expected labels and positive chart dimensions")
    row_h = height/len(labels)
    for label in labels:
        track = Rectangle(width=width*0.67, height=row_h*0.58, stroke_width=0,
                          fill_color=CARD_BG, fill_opacity=1)
        bar = track.copy().set_fill(color)
        name = _fit(_text(label, 21), width*0.27, row_h*0.65)
        chart.add(VGroup(track, bar, name.next_to(track, LEFT, buff=width*0.06)))
    chart.arrange(DOWN, buff=row_h*0.35, aligned_edge=RIGHT)
    return chart.set_probs(probs)


def make_paper_badge(citation_text):
    badge = _fit(_text(citation_text, 16, MUTED), 6, 0.26)
    return badge.move_to((STAGE_X[1], STAGE_Y[0], 0), aligned_edge=RIGHT+DOWN)


__all__ = [name for name in globals() if name.startswith("make_")] + ["ProbabilityBars"]
