"""Approved inverse-matrix episode, calculation episode, final v04: restored pauses and brief invertibility label.
Render: manim -qm main.py FindingInverseReel
Set INVERSE_CALC_FINAL=1 for 1080x1920/60; default draft is 540x960/30.
"""
from manim import *
import hashlib
import json
import os
from pathlib import Path
import edge_tts
from pydub import AudioSegment, silence
from mutagen.mp3 import MP3

ROOT = Path(__file__).resolve().parent
REFERENCE_CACHE = Path('tts_cache')
FINAL = os.environ.get('INVERSE_CALC_FINAL') == '1'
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
    'equation': 'To solve an equation, we apply the same operation to both sides.',
    'recap': 'An inverse matrix helps us solve a whole system.',
    'question': 'But how do we find it?',
    'target': 'The inverse turns A into the identity matrix.',
    'setup': 'Start with A, and place the identity matrix beside it.',
    'rule': 'Use row operations to turn the left side into the identity.',
    'whole': 'Apply every operation to the entire row.',
    'row1': 'First, subtract row two from row one.',
    'halves': 'Do this on both halves.',
    'row2': 'Now subtract the new row one from row two.',
    'found_left': 'The left side is now the identity.',
    'found_right': 'The right side is our inverse.',
    'why1': 'Those row operations undo A.',
    'why2': 'Applying the same operations to the identity builds the matrix that does the undoing.',
    'check': 'Multiply it by the original matrix, and we get the identity.',
    'summary': 'Turn A into the identity, and the identity becomes A inverse.',
    'closing_question': 'Then, why does this give us A inverse?',
}
SPOKEN_LINES = {
    key: text.replace(' A ', ' Ay ').replace(' A.', ' Ay.').replace(' A,', ' Ay,')
    for key, text in LINES.items()
}


def T(text, size=40, color=WHITE):
    # Same Text/Pango/BOLD configuration and runtime as the first video.
    return Text(text, font_size=size, color=color, weight='BOLD')


def tts(text):
    key = hashlib.sha1((VOICE + '+0%' + '+0%' + '+0Hz' + text).encode()).hexdigest()
    cached = REFERENCE_CACHE / f'{key}.mp3'
    prior = ROOT.parent / 'inverse_matrix' / 'tts_cache' / f'{key}.mp3'
    if not cached.exists() and prior.exists():
        cached = prior
    path = cached if cached.exists() else ROOT / 'tts_cache' / f'{key}.mp3'
    if not path.exists() or path.stat().st_size == 0:
        temporary = path.with_suffix('.pending.mp3')
        edge_tts.Communicate(text=text, voice=VOICE, rate='+0%', volume='+0%',
                             pitch='+0Hz').save_sync(str(temporary))
        MP3(str(temporary))
        temporary.replace(path)
    return path, MP3(str(path)).info.length


def paced_audio(path):
    """Preserve speech rate/pitch; trim empty ends and shorten long silent gaps."""
    cache=ROOT/'paced_cache'
    cache.mkdir(exist_ok=True)
    key=hashlib.sha1(path.read_bytes()+b'pace-v1-45db-450ms-180ms').hexdigest()
    out=cache/f'{key}.wav'
    if not out.exists():
        audio=AudioSegment.from_file(path)
        ranges=silence.detect_nonsilent(audio,min_silence_len=120,silence_thresh=-45,seek_step=5)
        if ranges:
            audio=audio[max(0,ranges[0][0]-40):min(len(audio),ranges[-1][1]+70)]
        gaps=silence.detect_silence(audio,min_silence_len=450,silence_thresh=-45,seek_step=5)
        for start,end in reversed(gaps):
            if start>0 and end<len(audio):
                # Keep both edges so consonants and breaths are not hard-cut.
                audio=audio[:start+90]+audio[end-90:]
        audio.export(out,format='wav')
    return out, len(AudioSegment.from_wav(out))/1000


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


def augmented(data):

    x_positions = [
        -2.25,
        -0.75,
        0.75,
        2.45
    ]

    row_gap = 0.95

    rows = len(data)

    y_start = (
        (rows - 1)
        * row_gap
        / 2
    )

    entries = VGroup()

    for i, row_data in enumerate(data):

        row = VGroup()

        for j, value in enumerate(row_data):

            obj = T(
                str(value),
                42,
                WHITE
            )

            obj.move_to([
                x_positions[j],
                y_start
                - i * row_gap,
                0
            ])

            row.add(obj)

        entries.add(row)

    top = (
        y_start + 0.58
    )

    bottom = (
        y_start
        - (rows - 1)
        * row_gap
        - 0.58
    )

    lx = -3.05
    rx = 3.25

    left = VGroup(

        Line(
            [lx + 0.28, top, 0],
            [lx, top, 0]
        ),

        Line(
            [lx, top, 0],
            [lx, bottom, 0]
        ),

        Line(
            [lx, bottom, 0],
            [lx + 0.28, bottom, 0]
        )

    ).set_stroke(
        WHITE,
        width=3
    )

    right = VGroup(

        Line(
            [rx - 0.28, top, 0],
            [rx, top, 0]
        ),

        Line(
            [rx, top, 0],
            [rx, bottom, 0]
        ),

        Line(
            [rx, bottom, 0],
            [rx - 0.28, bottom, 0]
        )

    ).set_stroke(
        WHITE,
        width=3
    )

    separator = Line(

        [0, top - 0.1, 0],

        [
            0,
            bottom + 0.1,
            0
        ],

        color=MUTED
    )

    separator.set_stroke(
        width=2
    )

    return VGroup(
        entries,
        VGroup(
            left,
            right
        ),
        separator
    )

class FindingInverseReel(Scene):
    def sfx(self, name='tick', gain=-18, offset=0):
        self.add_sound(str(ROOT / 'sfx' / f'{name}.wav'), gain=gain, time_offset=offset)

    def voice(self, index):
        text = LINES[index]
        spoken = SPOKEN_LINES.get(index, text)
        path, duration = paced_audio(tts(spoken)[0])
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

    def finish(self, start, duration, pause=.36):
        remaining = start + duration - self.time
        if remaining > 0:
            self.wait(remaining)
        self.wait(pause)

    def row_overlay(self, mat, values, source, target, duration):
        # Exact first-video sequence, using explicit numeric state after each transform.
        src, dst = mat[0][source], mat[0][target]
        result = [a-b for a,b in zip(values[target], values[source])]
        highlight = RoundedRectangle(width=6.15, height=.70, corner_radius=.12,
            stroke_color=YELLOW, stroke_width=2, fill_color=YELLOW, fill_opacity=.04).move_to(dst)
        self.sfx('tick', -20)
        self.play(Create(highlight), run_time=duration*.10)
        ghost = VGroup(*[T(str(-v),32,RED).move_to(dst[j].get_center()+UP*.52)
                         for j,v in enumerate(values[source])])
        label=T('−R₁' if source==0 else '−R₂',24,RED).next_to(ghost,LEFT,buff=.30)
        self.sfx('whoosh',-22)
        self.play(TransformFromCopy(src,ghost),FadeIn(label),run_time=duration*.27)
        self.play(ghost.animate.shift(DOWN*.52),label.animate.shift(DOWN*.52),run_time=duration*.20)
        self.sfx('tick',-13)
        self.play(*[Transform(dst[j],T(str(v),42,GREEN if v==0 else WHITE).move_to(dst[j]))
                    for j,v in enumerate(result)],FadeOut(ghost),FadeOut(label),run_time=duration*.27)
        self.play(FadeOut(highlight),run_time=duration*.07)
        values[target]=result

    def construct(self):
        self.caption=None
        self.cues=[]
        self.add(NumberPlane(x_range=[-5,5,1],y_range=[-9,9,1],
            background_line_style={'stroke_color':'#28303C','stroke_width':1,'stroke_opacity':.13},
            axis_config={'stroke_opacity':0}).set_z_index(-10))

        # Familiar equal operations on the two sides of an equation.
        eq=T('2x = 6',52).move_to([0,1.5,0])
        divided=formula([('2x ÷ 2',BLUE),('=',MUTED),('6 ÷ 2',WHITE)],44).move_to(eq)
        answer=T('x = 3',52,GREEN).move_to([0,-.2,0])
        s,d=self.voice('equation')
        self.sfx('tick',-19)
        self.play(Write(eq),run_time=d*.2)
        self.sfx('whoosh',-20)
        self.play(ReplacementTransform(eq,divided),run_time=d*.3)
        self.sfx('pop',-16)
        self.play(FadeIn(answer,shift=UP*.1),run_time=d*.2)
        self.finish(s,d)

        axb=formula([('A',WHITE),('x',BLUE),('=',MUTED),('b',WHITE)],52).move_to([0,1.5,0])
        solved=formula([('x',BLUE),('=',MUTED),('A⁻¹',YELLOW),('b',WHITE)],56).move_to([0,-.3,0])
        s,d=self.voice('recap')
        self.play(FadeOut(divided),FadeOut(answer),FadeIn(axb),run_time=d*.25)
        self.sfx('whoosh',-22)
        self.play(FadeIn(solved,shift=UP*.12),run_time=d*.4)
        self.finish(s,d)
        box=SurroundingRectangle(solved[2],color=YELLOW,buff=.16)
        question=T('How do we find A⁻¹?',34,YELLOW).move_to([0,-2.1,0])
        s,d=self.voice('question')
        self.play(Create(box),FadeIn(question),run_time=d*.6)
        self.finish(s,d)

        title=T('Finding the Inverse',47,YELLOW).move_to([0,5,0])
        line=Line([-2.5,4.52,0],[2.5,4.52,0],color=YELLOW)
        identity=formula([('A⁻¹',YELLOW),('A',WHITE),('=',MUTED),('I',GREEN)],56).move_to([0,1.3,0])
        condition=T('if A is invertible',27,MUTED).move_to([0,-3.7,0])
        s,d=self.voice('target')
        self.sfx('impact',-20)
        self.play(FadeOut(axb),FadeOut(solved),FadeOut(box),FadeOut(question),
                  FadeIn(title),GrowFromCenter(line),FadeIn(identity),FadeIn(condition),run_time=d*.5)
        self.play(Indicate(identity[1],color=YELLOW),Indicate(identity[3],color=GREEN),run_time=d*.23)
        self.finish(s,d)

        values=[[2,1,1,0],[1,1,0,1]]
        mat=augmented(values).move_to([0,.8,0])
        left_entries=VGroup(*[mat[0][i][j] for i in range(2) for j in range(2)])
        right_entries=VGroup(*[mat[0][i][j] for i in range(2) for j in range(2,4)])
        labels=VGroup(T('A',36,BLUE),T('I',36,GREEN))
        labels[0].move_to([left_entries.get_center()[0],2.55,0])
        labels[1].move_to([right_entries.get_center()[0],2.55,0])
        s,d=self.voice('setup')
        self.play(FadeOut(identity),FadeOut(condition),FadeIn(mat[1]),FadeIn(mat[2]),run_time=d*.15)
        self.sfx('tick',-18)
        self.play(FadeIn(left_entries),FadeIn(labels[0]),run_time=d*.23)
        self.sfx('tick',-18)
        self.play(FadeIn(right_entries),FadeIn(labels[1]),run_time=d*.23)
        self.add(mat)
        self.finish(s,d)
        target=T('left side → I',31,GREEN).move_to([0,-1.3,0])
        left_box=SurroundingRectangle(left_entries,color=BLUE,buff=.2)
        s,d=self.voice('rule')
        self.play(Create(left_box),FadeIn(target),run_time=d*.5)
        self.finish(s,d)
        full_row=RoundedRectangle(width=6.15,height=.7,corner_radius=.12,
             stroke_color=YELLOW,stroke_width=2,fill_color=YELLOW,fill_opacity=.04).move_to(mat[0][0])
        s,d=self.voice('whole')
        self.play(FadeOut(left_box),Create(full_row),run_time=d*.3)
        self.play(full_row.animate.move_to(mat[0][1]),run_time=d*.3)
        self.play(FadeOut(full_row),run_time=d*.12)
        self.finish(s,d)

        operation=T('R₁ ← R₁ − R₂',36,YELLOW).move_to([0,-1.45,0])
        s,d=self.voice('row1')
        self.play(FadeOut(target),FadeIn(operation),run_time=.18)
        self.row_overlay(mat,values,1,0,d*.82)
        self.finish(s,d)
        halves=VGroup(*[SurroundingRectangle(VGroup(*mat[0][0][j:j+2]),color=YELLOW,buff=.14)
                       for j in (0,2)])
        s,d=self.voice('halves')
        self.play(Create(halves),run_time=d*.4)
        self.play(FadeOut(halves),run_time=d*.22)
        self.finish(s,d)
        s,d=self.voice('row2')
        new_operation=T('R₂ ← R₂ − R₁',36,YELLOW).move_to(operation)
        self.play(ReplacementTransform(operation,new_operation),run_time=.18)
        self.row_overlay(mat,values,0,1,d*.82)
        self.finish(s,d)
        assert values==[[1,0,1,-1],[0,1,-1,2]]

        s,d=self.voice('found_left')
        self.sfx('tick',-17)
        self.play(FadeOut(new_operation),labels[0].animate.become(T('I',36,GREEN).move_to(labels[0])),
                  *[mat[0][i][i].animate.set_color(GREEN) for i in range(2)],run_time=d*.5)
        self.finish(s,d)
        inverse_box=SurroundingRectangle(right_entries,color=YELLOW,buff=.23)
        s,d=self.voice('found_right')
        self.sfx('impact',-20)
        self.play(Create(inverse_box),Transform(labels[1],T('A⁻¹',36,YELLOW).move_to(labels[1])),run_time=d*.55)
        self.finish(s,d)

        flow1=formula([('A',BLUE),('→',MUTED),('I',GREEN)],50).move_to([0,1.5,0])
        flow2=formula([('I',GREEN),('→',MUTED),('A⁻¹',YELLOW)],50).move_to([0,-.3,0])
        same=T('same row operations',29,MUTED).move_to([0,-2,0])
        s,d=self.voice('why1')
        self.play(FadeOut(mat),FadeOut(labels),FadeOut(inverse_box),FadeIn(flow1),run_time=d*.55)
        self.finish(s,d)
        s,d=self.voice('why2')
        self.sfx('whoosh',-22)
        self.play(FadeIn(flow2),FadeIn(same),run_time=d*.36)
        self.play(Indicate(flow1[1],color=YELLOW),Indicate(flow2[1],color=YELLOW),run_time=d*.25)
        self.finish(s,d)

        inv=matrix([[1,-1],[-1,2]])
        original=matrix([[2,1],[1,1]])
        equal=T('=',42,MUTED)
        ident=matrix([[1,0],[0,1]],[[GREEN,MUTED],[MUTED,GREEN]])
        product=VGroup(inv,original,equal,ident).arrange(RIGHT,buff=.3)
        product.scale_to_fit_width(7.5).move_to([0,.9,0])
        check_labels=VGroup(T('A⁻¹',28,YELLOW),T('A',28,BLUE),T('I',28,GREEN))
        for label,obj in zip(check_labels,[inv,original,ident]): label.next_to(obj,DOWN,buff=.35)
        s,d=self.voice('check')
        self.play(FadeOut(flow1),FadeOut(flow2),FadeOut(same),FadeIn(inv),FadeIn(original),
                  FadeIn(equal),FadeIn(ident[1]),FadeIn(check_labels),run_time=d*.28)
        for i in range(2):
            for j in range(2):
                self.sfx('tick',-18)
                self.play(FadeIn(ident[0][i][j]),run_time=d*.12)
        self.add(product)
        self.finish(s,d)

        summary=formula([('[ A | I ]',BLUE),('→',MUTED),('[ I | A⁻¹ ]',YELLOW)],42)
        summary.scale_to_fit_width(7.3).move_to([0,1,0])
        ending=VGroup(T('turn A into I',35,WHITE),T('read off A⁻¹',35,YELLOW)).arrange(DOWN,buff=.5)
        ending.move_to([0,-1.3,0])
        s,d=self.voice('summary')
        self.sfx('whoosh',-22)
        self.play(FadeOut(product),FadeOut(check_labels),FadeIn(summary),run_time=d*.3)
        self.play(LaggedStart(*[FadeIn(t,shift=UP*.08) for t in ending],lag_ratio=.3),run_time=d*.4)
        self.finish(s,d)
        closing=VGroup(T('Then, why does this',34,YELLOW),
                       T('give us A⁻¹?',34,YELLOW)).arrange(DOWN,buff=.18)
        closing.move_to([0,-1.3,0])
        s,d=self.voice('closing_question')
        self.sfx('impact',-23)
        self.play(FadeOut(ending),FadeIn(closing,shift=UP*.07),run_time=d*.4)
        self.finish(s,d,pause=.6)
        (ROOT/'review'/('timing_final.json' if FINAL else 'timing_v04.json')).write_text(json.dumps({
            'voice':VOICE,'resolution':[config.pixel_width,config.pixel_height],
            'fps':config.frame_rate,'duration':self.time,'cues':self.cues},indent=2))

if __name__=='__main__':
    for key,text in LINES.items():
        path,duration=paced_audio(tts(SPOKEN_LINES.get(key,text))[0])
        print(f'{key}: {duration:.2f}s {text}',flush=True)
