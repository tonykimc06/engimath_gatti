"""Approved inverse-matrix episode, draft v04: remove order explanation.
Render: manim -qm main.py InverseMatrixReel
Set INVERSE_FINAL=1 for 1080x1920/60; default draft is 540x960/30.
"""
from manim import *
import hashlib
import json
import os
from pathlib import Path
import edge_tts
from mutagen.mp3 import MP3

ROOT = Path(__file__).resolve().parent
REFERENCE_CACHE = Path('tts_cache')
FINAL = os.environ.get('INVERSE_FINAL') == '1'
config.pixel_width = 1080 if FINAL else 540
config.pixel_height = 1920 if FINAL else 960
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 60 if FINAL else 30
config.background_color = '#0B0F17'
WHITE, MUTED = '#F4F7FB', '#8995A5'
BLUE, PURPLE, GREEN = '#63B3FF', '#B59CFF', '#62D394'
YELLOW, RED = '#FFD166', '#FF6B6B'
VOICE = 'en-US-AndrewMultilingualNeural'
LINES = {
    'intro': "You've solved systems like this before.",
    'matrix': "Collect the coefficients into a matrix called A.",
    'unknowns': "Put the unknowns in a column vector, x.",
    'right': "The numbers on the right form the vector b.",
    'row1': "The first row gives two x plus y equals five.",
    'row2': "The second row gives x plus y equals three.",
    'axb': "So both equations become one statement: A times x equals b.",
    'isolate': "So, how do we get x by itself?",
    'scalar': "Think about the simpler equation, two x equals six.",
    'half': "Multiply both sides by one half.",
    'one': "One half times two is one, leaving x equals three.",
    'undo': "Can we undo a matrix, too?",
    'inverse': "For a square matrix, this undoing operation is called the inverse.",
    'left': "Multiply both sides on the left by A inverse.",
    'identity': "A inverse times A is the identity matrix.",
    'diagonal': "It has ones on the diagonal and zeros elsewhere.",
    'unchanged': "Multiplying by it keeps every entry of the vector unchanged.",
    'numbers': "For our system, x equals two, and y equals one.",
    'check': "Both original equations check out.",
    'question': "Then, how do we find the inverse matrix?",
}

# Speech-only phonetic spelling; mathematical captions retain the letter A.
SPOKEN_LINES = {
    'axb': "So both equations become one statement: Ay times x equals b.",
}


def T(text, size=40, color=WHITE):
    # Same Text/Pango/BOLD configuration and runtime as the first video.
    return Text(text, font_size=size, color=color, weight='BOLD')


def tts(text):
    key = hashlib.sha1((VOICE + '+0%' + '+0%' + '+0Hz' + text).encode()).hexdigest()
    cached = REFERENCE_CACHE / f'{key}.mp3'
    path = cached if cached.exists() else ROOT / 'tts_cache' / f'{key}.mp3'
    if not path.exists() or path.stat().st_size == 0:
        temporary = path.with_suffix('.pending.mp3')
        edge_tts.Communicate(text=text, voice=VOICE, rate='+0%', volume='+0%',
                             pitch='+0Hz').save_sync(str(temporary))
        MP3(str(temporary))
        temporary.replace(path)
    return path, MP3(str(path)).info.length


def matrix(data, colors=None):
    """Native Text and Line brackets, matching reference stroke/row spacing."""
    nr, nc = len(data), len(data[0])
    col_gap, row_gap = 1.12, 0.95
    entries = VGroup()
    for i, row in enumerate(data):
        cells = VGroup()
        for j, value in enumerate(row):
            color = colors[i][j] if colors else WHITE
            cell = T(str(value), 42, color).move_to([
                (j - (nc - 1) / 2) * col_gap,
                ((nr - 1) / 2 - i) * row_gap, 0])
            cells.add(cell)
        entries.add(cells)
    left_x = -(nc - 1) * col_gap / 2 - 0.53
    right_x = -left_x
    top = (nr - 1) * row_gap / 2 + 0.58
    brackets = VGroup()
    for x, direction in [(left_x, 1), (right_x, -1)]:
        bracket = VMobject(color=WHITE, stroke_width=3)
        bracket.set_points_as_corners([
            [x + direction * 0.24, top, 0], [x, top, 0],
            [x, -top, 0], [x + direction * 0.24, -top, 0]])
        brackets.add(bracket)
    return VGroup(entries, brackets)


def formula(parts, size=54, buff=0.22):
    return VGroup(*[T(s, size, c) for s, c in parts]).arrange(RIGHT, buff=buff)


def half():
    top, bottom = T('1', 35, YELLOW), T('2', 35, YELLOW)
    line = Line(LEFT * .23, RIGHT * .23, color=YELLOW, stroke_width=2)
    top.next_to(line, UP, buff=.08)
    bottom.next_to(line, DOWN, buff=.08)
    return VGroup(top, line, bottom)


class InverseMatrixReel(Scene):
    def sfx(self, name='tick', gain=-18, offset=0):
        self.add_sound(str(ROOT / 'sfx' / f'{name}.wav'), gain=gain, time_offset=offset)

    def voice(self, index):
        text = LINES[index]
        spoken = SPOKEN_LINES.get(index, text)
        path, duration = tts(spoken)
        start = self.time
        self.cues.append(dict(index=list(LINES).index(index) + 1, segment=index, start=round(start, 3),
                              duration=round(duration, 3), text=text, spoken=spoken))
        self.add_sound(str(path))
        caption = T(text, 28)
        if caption.width > 7.2:
            caption.scale_to_fit_width(7.2)
        caption.move_to([0, -5.25, 0]).set_z_index(50)
        animations = [FadeIn(caption, shift=UP * .02)]
        if self.caption is not None:
            animations.append(FadeOut(self.caption, shift=DOWN * .02))
        self.play(*animations, run_time=.08)
        self.caption = caption
        return start, duration

    def finish(self, start, duration, pause=.22):
        remaining = start + duration - self.time
        if remaining > 0:
            self.wait(remaining)
        self.wait(pause)

    def construct(self):
        self.caption = None
        self.cues = []
        grid = NumberPlane(x_range=[-5, 5, 1], y_range=[-9, 9, 1],
            background_line_style={'stroke_color': '#28303C', 'stroke_width': 1,
                                   'stroke_opacity': .13},
            axis_config={'stroke_opacity': 0}).set_z_index(-10)
        self.add(grid)

        # Familiar equations, with a clear purpose before introducing notation.
        rows = VGroup()
        for i, vals in enumerate([['2', 'x', '+', '1', 'y', '=', '5'],
                                  ['1', 'x', '+', '1', 'y', '=', '3']]):
            row = VGroup(*[T(v, 40, BLUE if j == 1 else PURPLE if j == 4
                            else MUTED if j in (2, 5) else WHITE)
                           for j, v in enumerate(vals)])
            for cell, x in zip(row, [-2.1, -1.7, -.95, -.25, .15, .95, 1.75]):
                cell.move_to([x, 2.15 - i * .95, 0])
            row[3].set_opacity(0)
            if i == 1:
                row[0].set_opacity(0)
            rows.add(row)
        s, d = self.voice('intro')
        self.sfx(gain=-19)
        self.sfx(gain=-19, offset=.35)
        self.play(LaggedStart(*[Write(row) for row in rows], lag_ratio=.22),
                  run_time=min(1.25, d * .70))
        self.finish(s, d)
        # Build A, x, b one at a time, preserving the coefficient mapping.
        a = matrix([[2, 1], [1, 1]])
        xv = matrix([['x'], ['y']], [[BLUE], [PURPLE]])
        eq = T('=', 44, MUTED)
        b = matrix([[5], [3]])
        explicit = VGroup(a, xv, eq, b).arrange(RIGHT, buff=.38).move_to([0, -.65, 0])
        labels = VGroup(T('A', 38), T('x', 38, BLUE), T('b', 38))
        for label, obj in zip(labels, [a, xv, b]):
            label.next_to(obj, DOWN, buff=.37)
        s, d = self.voice('matrix')
        self.sfx(gain=-18)
        self.play(rows[0][3].animate.set_opacity(1),
                  rows[1][0].animate.set_opacity(1), rows[1][3].animate.set_opacity(1),
                  run_time=d*.2)
        self.sfx('whoosh', -20)
        self.play(FadeIn(a[1]),
                  *[TransformFromCopy(rows[i][j], a[0][i][k])
                    for i in range(2) for k, j in enumerate([0, 3])],
                  FadeIn(labels[0]), run_time=d*.5)
        self.add(a)
        self.finish(s, d)
        s, d = self.voice('unknowns')
        self.sfx('whoosh', -22)
        self.play(FadeIn(xv[1]), TransformFromCopy(rows[0][1], xv[0][0][0]),
                  TransformFromCopy(rows[0][4], xv[0][1][0]), FadeIn(labels[1]), run_time=d*.6)
        self.add(xv)
        self.finish(s, d)
        s, d = self.voice('right')
        self.sfx('whoosh', -22)
        self.play(FadeIn(b[1]), FadeIn(eq), FadeIn(labels[2]),
                  *[TransformFromCopy(rows[i][6], b[0][i][0]) for i in range(2)], run_time=d*.6)
        self.add(explicit, labels)
        self.finish(s, d)

        # Row-by-vector multiplication reconstructs each familiar equation.
        row_box = SurroundingRectangle(a[0][0], color=YELLOW, buff=.14, corner_radius=.08)
        vector_box = SurroundingRectangle(xv, color=BLUE, buff=.12)
        rhs_box = SurroundingRectangle(b[0][0], color=YELLOW, buff=.14)
        row_calc = formula([('2·x', BLUE), ('+', MUTED), ('1·y', PURPLE),
                            ('=', MUTED), ('5', WHITE)], 36).move_to([0, -3.5, 0])
        s, d = self.voice('row1')
        self.sfx(gain=-18)
        self.play(Create(row_box), Create(vector_box), Create(rhs_box), run_time=d*.24)
        self.play(TransformFromCopy(a[0][0][0], row_calc[0]),
                  TransformFromCopy(a[0][0][1], row_calc[2]),
                  TransformFromCopy(b[0][0][0], row_calc[4]),
                  FadeIn(row_calc[1]), FadeIn(row_calc[3]), run_time=d*.38)
        self.add(row_calc)
        self.finish(s, d)
        second_calc = formula([('1·x', BLUE), ('+', MUTED), ('1·y', PURPLE),
                               ('=', MUTED), ('3', WHITE)], 36).move_to(row_calc)
        s, d = self.voice('row2')
        self.sfx('whoosh', -22)
        self.play(row_box.animate.move_to(a[0][1]), rhs_box.animate.move_to(b[0][1]),
                  ReplacementTransform(row_calc, second_calc), run_time=d*.5)
        self.finish(s, d)

        axb = formula([('A', WHITE), ('x', BLUE), ('=', MUTED), ('b', WHITE)])
        axb.move_to([0, 2.05, 0])
        s, d = self.voice('axb')
        self.sfx('whoosh', -22)
        self.play(FadeOut(rows), FadeOut(explicit), FadeOut(row_box), FadeOut(vector_box),
                  FadeOut(rhs_box), FadeOut(second_calc),
                  TransformFromCopy(labels[0], axb[0]), TransformFromCopy(labels[1], axb[1]),
                  FadeIn(axb[2]), TransformFromCopy(labels[2], axb[3]),
                  FadeOut(labels), run_time=d*.55)
        self.add(axb)
        self.finish(s, d)
        s, d = self.voice('isolate')
        xbox = SurroundingRectangle(axb[1], color=BLUE, buff=.14)
        self.play(Create(xbox), run_time=d*.4)
        self.finish(s, d)

        # Ordinary reciprocal: show multiplication by one, not a magical jump.
        scalar = formula([('2', WHITE), ('x', BLUE), ('=', MUTED), ('6', WHITE)], 48)
        scalar.move_to([0, -.5, 0])
        s, d = self.voice('scalar')
        self.play(FadeOut(xbox), FadeIn(scalar), run_time=d*.42)
        self.finish(s, d)
        undo = VGroup(half(), T('·', 36, MUTED),
                      formula([('2', WHITE), ('x', BLUE)], 48, buff=.05),
                      T('=', 48, MUTED), half(), T('·', 36, MUTED), T('6', 48))
        undo.arrange(RIGHT, buff=.22).move_to(scalar)
        s, d = self.voice('half')
        self.sfx('whoosh', -20)
        self.play(ReplacementTransform(scalar, undo), run_time=d*.58)
        half_boxes = VGroup(*[SurroundingRectangle(undo[i], color=YELLOW, buff=.1)
                             for i in (0, 4)])
        self.play(Create(half_boxes), run_time=d*.2)
        self.finish(s, d)
        s, d = self.voice('one')
        one_x = formula([('1·x', BLUE), ('=', MUTED), ('3', GREEN)], 48).move_to(undo)
        self.sfx('tick', -17)
        self.play(FadeOut(half_boxes), ReplacementTransform(undo, one_x), run_time=d*.35)
        scalar_result = T('x = 3', 51, GREEN).move_to([0, -2.0, 0])
        self.sfx('pop', -16)
        self.play(FadeIn(scalar_result, shift=UP*.12), run_time=d*.25)
        self.finish(s, d)

        s, d = self.voice('undo')
        self.play(FadeOut(one_x), FadeOut(scalar_result),
                  Indicate(axb[0], color=YELLOW, scale_factor=1.15), run_time=d*.6)
        self.finish(s, d)
        title = T('Inverse Matrix', 50, YELLOW).move_to([0, 5, 0])
        title_line = Line([-1.9, 4.52, 0], [1.9, 4.52, 0], color=YELLOW)
        inverse = T('A⁻¹', 60, YELLOW).move_to([0, -.4, 0])
        inverse_label = T('undo multiplication by A', 28, MUTED).move_to([0, -1.6, 0])
        s, d = self.voice('inverse')
        self.sfx('impact', -20)
        self.play(FadeIn(title, shift=UP*.12), GrowFromCenter(title_line),
                  FadeIn(inverse), FadeIn(inverse_label), run_time=d*.55)
        self.finish(s, d)
        condition = T('if A has an inverse', 28, MUTED).move_to([0, -2.9, 0])
        # Left multiplication: the position brings A^-1 next to A.
        expanded = formula([('A⁻¹', YELLOW), ('A', WHITE), ('x', BLUE),
                            ('=', MUTED), ('A⁻¹', YELLOW), ('b', WHITE)], 50)
        expanded.move_to([0, 1.35, 0])
        s, d = self.voice('left')
        self.sfx('whoosh', -20)
        self.play(ReplacementTransform(axb[0], expanded[1]),
                  ReplacementTransform(axb[1], expanded[2]),
                  ReplacementTransform(axb[2], expanded[3]),
                  ReplacementTransform(axb[3], expanded[5]),
                  TransformFromCopy(inverse, expanded[0]),
                  TransformFromCopy(inverse, expanded[4]), FadeOut(inverse),
                  FadeOut(inverse_label), FadeIn(condition), run_time=d*.55)
        self.remove(axb)
        self.add(expanded)
        highlights = VGroup(*[SurroundingRectangle(expanded[i], color=YELLOW, buff=.12)
                              for i in (0, 4)])
        self.play(Create(highlights), run_time=d*.18)
        self.finish(s, d)
        identity_eq = formula([('I', GREEN), ('x', BLUE), ('=', MUTED),
                               ('A⁻¹', YELLOW), ('b', WHITE)], 54).move_to([0, 1.9, 0])
        identity_label = T('identity matrix', 28, GREEN).move_to([0, -.1, 0])
        s, d = self.voice('identity')
        self.sfx('tick', -15)
        self.play(ReplacementTransform(VGroup(expanded[0], expanded[1]), identity_eq[0]),
                  *[ReplacementTransform(expanded[i], identity_eq[j])
                    for i, j in [(2, 1), (3, 2), (4, 3), (5, 4)]],
                  FadeOut(highlights), FadeIn(identity_label), run_time=d*.6)
        self.remove(expanded)
        self.add(identity_eq)
        self.finish(s, d)

        # Concrete identity matrix; no numerical inverse is ever revealed.
        imat = matrix([[1, 0], [0, 1]], [[GREEN, MUTED], [MUTED, GREEN]])
        id_display = VGroup(T('I', 42, GREEN), T('=', 38, MUTED), imat)
        id_display.arrange(RIGHT, buff=.3).scale(.82).move_to([0, -1.55, 0])
        s, d = self.voice('diagonal')
        self.play(FadeOut(condition), FadeIn(id_display), run_time=d*.32)
        self.sfx(gain=-18)
        self.play(Indicate(imat[0][0][0], color=GREEN), Indicate(imat[0][1][1], color=GREEN),
                  run_time=d*.22)
        self.play(Indicate(imat[0][0][1], color=WHITE), Indicate(imat[0][1][0], color=WHITE),
                  run_time=d*.22)
        self.finish(s, d)
        identity_product = VGroup(matrix([[1, 0], [0, 1]], [[GREEN, MUTED], [MUTED, GREEN]]),
                                  matrix([['x'], ['y']], [[BLUE], [PURPLE]]),
                                  T('=', 40, MUTED),
                                  matrix([['x'], ['y']], [[BLUE], [PURPLE]]))
        identity_product.arrange(RIGHT, buff=.3).scale(.86).move_to([0, -1.5, 0])
        s, d = self.voice('unchanged')
        self.sfx('whoosh', -22)
        self.play(FadeOut(id_display), FadeIn(identity_product), run_time=d*.38)
        self.play(Indicate(identity_product[1][0][0], color=BLUE),
                  Indicate(identity_product[3][0][0], color=BLUE), run_time=d*.2)
        self.play(Indicate(identity_product[1][0][1], color=PURPLE),
                  Indicate(identity_product[3][0][1], color=PURPLE), run_time=d*.2)
        self.finish(s, d)

        answer = formula([('x', BLUE), ('=', MUTED), ('A⁻¹', YELLOW), ('b', WHITE)], 62)
        answer.move_to([0, 1.8, 0])
        s, d = self.voice('numbers')
        self.sfx('pop', -16)
        self.play(FadeOut(identity_eq[0]),
                  *[ReplacementTransform(identity_eq[i], answer[i-1]) for i in range(1, 5)],
                  FadeOut(identity_label), FadeOut(identity_product), FadeIn(condition), run_time=d*.28)
        self.remove(identity_eq)
        self.add(answer)
        answer_box = SurroundingRectangle(answer, color=YELLOW, buff=.24, stroke_width=2)
        self.play(Create(answer_box), run_time=d*.16)
        result = VGroup(matrix([['x'], ['y']], [[BLUE], [PURPLE]]), T('=', 42, MUTED),
                        matrix([[2], [1]], [[GREEN], [GREEN]]))
        result.arrange(RIGHT, buff=.42).scale(.88).move_to([0, -.7, 0])
        self.sfx(gain=-17)
        self.play(FadeIn(result, shift=UP*.12), run_time=d*.34)
        self.finish(s, d)
        checks = VGroup(T('2·2 + 1 = 5', 33, GREEN), T('2 + 1 = 3', 33, GREEN))
        checks.arrange(DOWN, buff=.3).move_to([0, -2.9, 0])
        s, d = self.voice('check')
        self.sfx(gain=-18)
        self.sfx(gain=-18, offset=.5)
        self.play(FadeOut(condition), LaggedStart(*[FadeIn(line) for line in checks], lag_ratio=.45),
                  run_time=d*.65)
        self.finish(s, d, pause=.4)

        question = VGroup(T('Then, how do we find', 33, YELLOW),
                          T('the inverse matrix?', 33, YELLOW)).arrange(DOWN, buff=.16)
        question.move_to([0, -2.5, 0])
        s, d = self.voice('question')
        self.sfx('impact', -23)
        self.play(FadeOut(result), FadeOut(checks),
                  FadeIn(question, shift=UP*.07), run_time=d*.4)
        self.finish(s, d, pause=.6)
        (ROOT / 'review' / ('timing_final.json' if FINAL else 'timing_v04.json')).write_text(json.dumps({
            'voice': VOICE, 'resolution': [config.pixel_width, config.pixel_height],
            'fps': config.frame_rate, 'duration': self.time, 'cues': self.cues}, indent=2))


if __name__ == '__main__':
    for i, (key, line) in enumerate(LINES.items()):
        path, duration = tts(SPOKEN_LINES.get(key, line))
        print(f'{i+1:02d} {duration:.2f}s {line}', flush=True)
