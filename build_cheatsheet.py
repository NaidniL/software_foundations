from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "output" / "pdf"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "LF_PLF_期末双面CheatSheet.pdf"

FONT = "/Library/Fonts/Arial Unicode.ttf"
MONO = "/System/Library/Fonts/Supplemental/Andale Mono.ttf"
pdfmetrics.registerFont(TTFont("AU", FONT))
pdfmetrics.registerFont(TTFont("Mono", MONO))

INK = colors.HexColor("#111827")
MUTED = colors.HexColor("#4B5563")
BLUE = colors.HexColor("#174A7E")
BLUE_BG = colors.HexColor("#EAF2F8")
GREEN = colors.HexColor("#166534")
GREEN_BG = colors.HexColor("#ECFDF3")
RED = colors.HexColor("#991B1B")
RED_BG = colors.HexColor("#FEF2F2")
GOLD = colors.HexColor("#854D0E")
GOLD_BG = colors.HexColor("#FFF7D6")
GRID = colors.HexColor("#AAB5C0")
LIGHT = colors.HexColor("#F5F7F9")


styles = {
    "title": ParagraphStyle(
        "title", fontName="AU", fontSize=11.2, leading=12.2, textColor=INK,
        alignment=TA_CENTER, spaceAfter=1.8 * mm,
    ),
    "subtitle": ParagraphStyle(
        "subtitle", fontName="AU", fontSize=5.8, leading=6.5, textColor=MUTED,
        alignment=TA_CENTER, spaceAfter=1.2 * mm,
    ),
    "h1": ParagraphStyle(
        "h1", fontName="AU", fontSize=8.25, leading=9.15, textColor=colors.white,
        backColor=BLUE, borderPadding=(1.0, 2.4, 1.0, 2.4),
        spaceBefore=1.4, spaceAfter=1.5, keepWithNext=True,
    ),
    "h2": ParagraphStyle(
        "h2", fontName="AU", fontSize=7.2, leading=8.05, textColor=BLUE,
        spaceBefore=1.2, spaceAfter=0.7, keepWithNext=True,
    ),
    "body": ParagraphStyle(
        "body", fontName="AU", fontSize=6.25, leading=7.2, textColor=INK,
        alignment=TA_LEFT, spaceAfter=0.85,
    ),
    "tiny": ParagraphStyle(
        "tiny", fontName="AU", fontSize=5.65, leading=6.45, textColor=INK,
        alignment=TA_LEFT, spaceAfter=0.6,
    ),
    "code": ParagraphStyle(
        "code", fontName="AU", fontSize=5.4, leading=6.25, textColor=INK,
        leftIndent=2.2, rightIndent=1.0, spaceBefore=0.4, spaceAfter=0.8,
        backColor=LIGHT, borderPadding=(1.2, 1.6, 1.2, 1.6),
    ),
    "note": ParagraphStyle(
        "note", fontName="AU", fontSize=6.05, leading=6.95, textColor=GOLD,
        backColor=GOLD_BG, borderColor=colors.HexColor("#E7C866"),
        borderWidth=0.35, borderPadding=2.0, spaceBefore=0.6, spaceAfter=1.0,
    ),
    "danger": ParagraphStyle(
        "danger", fontName="AU", fontSize=6.05, leading=6.95, textColor=RED,
        backColor=RED_BG, borderColor=colors.HexColor("#E7A3A3"),
        borderWidth=0.35, borderPadding=2.0, spaceBefore=0.6, spaceAfter=1.0,
    ),
    "good": ParagraphStyle(
        "good", fontName="AU", fontSize=6.05, leading=6.95, textColor=GREEN,
        backColor=GREEN_BG, borderColor=colors.HexColor("#9BD3AD"),
        borderWidth=0.35, borderPadding=2.0, spaceBefore=0.6, spaceAfter=1.0,
    ),
}


def P(text, style="body"):
    return Paragraph(text, styles[style])


def H1(text):
    return P(escape(text), "h1")


def H2(text):
    return P(escape(text), "h2")


def C(text):
    return P(escape(text).replace("\n", "<br/>").replace(" ", "&#160;"), "code")


def B(text):
    return f"<b>{escape(text)}</b>"


def M(text):
    return f'<font name="Mono">{escape(text)}</font>'


def bullet(items, style="body"):
    return [P("• " + item, style) for item in items]


def small_table(rows, widths, header=True, font=5.05):
    data = [[Paragraph(cell, ParagraphStyle(
        "cell", parent=styles["tiny"], fontSize=font, leading=font + 0.65,
        spaceAfter=0,
    )) for cell in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.28, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 1.6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 1.6),
        ("TOPPADDING", (0, 0), (-1, -1), 1.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2),
    ]
    if header:
        commands += [
            ("BACKGROUND", (0, 0), (-1, 0), BLUE_BG),
            ("TEXTCOLOR", (0, 0), (-1, 0), BLUE),
        ]
    t.setStyle(TableStyle(commands))
    return t


PAGE_W, PAGE_H = A4
MARGIN_X = 7.5 * mm
TOP = 14.5 * mm
BOTTOM = 7.5 * mm
GUTTER = 3.0 * mm
COL_W = (PAGE_W - 2 * MARGIN_X - 2 * GUTTER) / 3
FRAME_H = PAGE_H - TOP - BOTTOM


def header_footer(canvas, doc, side):
    canvas.saveState()
    canvas.setFont("AU", 5.6)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN_X, PAGE_H - 6.3 * mm, f"Software Foundations 期末速查｜{side}")
    canvas.drawRightString(PAGE_W - MARGIN_X, PAGE_H - 6.3 * mm, "LF + PLF｜A4 双面")
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.35)
    canvas.line(MARGIN_X, PAGE_H - 8.0 * mm, PAGE_W - MARGIN_X, PAGE_H - 8.0 * mm)
    canvas.setFont("AU", 4.8)
    canvas.drawCentredString(PAGE_W / 2, 3.5 * mm, f"{doc.page} / 2")
    canvas.restoreState()


frames = []
for i in range(3):
    frames.append(Frame(
        MARGIN_X + i * (COL_W + GUTTER), BOTTOM, COL_W, FRAME_H,
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
        id=f"col{i+1}",
        showBoundary=0,
    ))

doc = BaseDocTemplate(
    str(OUT), pagesize=A4,
    leftMargin=MARGIN_X, rightMargin=MARGIN_X, topMargin=TOP, bottomMargin=BOTTOM,
    title="LF PLF 期末双面 Cheat Sheet",
    author="Codex",
)
doc.addPageTemplates([
    PageTemplate("front", frames=frames, onPage=lambda c, d: header_footer(c, d, "正面：Coq / LF / Imp / Hoare")),
    PageTemplate("back", frames=frames, onPage=lambda c, d: header_footer(c, d, "背面：PLF / 类型系统 / 引用 / 元理论")),
])

story = []
story += [
    P("LF + PLF 期末双面 Cheat Sheet", "title"),
    P("按 2024 回忆卷题型 + 你在 MoreStlc / Sub / Typechecking / Types / StlcProp 的修改重点编排", "subtitle"),
    H1("1  Coq 语法、Fixpoint、Inductive"),
    H2("Definition / Fixpoint / Inductive"),
    P(f"{B('Definition')} 定义非递归项；{B('Fixpoint')} 定义结构递归函数；{B('Inductive')} 同时引入类型/命题及其构造子，并自动生成归纳原理。"),
    C("""Fixpoint f (x:A) : B :=
  match x with
  | C0 => ...
  | C1 x' => ... f x' ...   (* 必须递归到结构子项 *)
  end.

Inductive ev : nat -> Prop :=
| ev_0  : ev 0
| ev_SS : forall n, ev n -> ev (S (S n))."""),
    P(f"{B('结构递归检查')}：某个参数每次递归调用必须明显变小；需要指定时写 {M('{struct x}')}。函数应使用 {M('Fixpoint')}，推导关系/闭包/语义通常用 {M('Inductive ... : Prop')}。", "note"),
    H2("归纳原理长什么样"),
    C("""nat_ind :
 forall P:nat->Prop,
 P 0 ->
 (forall n, P n -> P (S n)) ->
 forall n, P n

ev_ind :
 forall P:nat->Prop,
 P 0 ->
 (forall n, ev n -> P n -> P (S(S n))) ->
 forall n, ev n -> P n"""),
    P(f"对数据归纳：{M('induction n')}；对推导归纳：{M('induction H')}。若 IH 太弱，先 {M('generalize dependent y')}；要保留表达式形状，先 {M('remember e as x eqn:Heq')}。"),
    H2("回忆卷：count 命题模板"),
    C("""Inductive count (P:nat->Prop)
    : list nat -> nat -> Prop :=
| count_nil : count P [] 0
| count_yes : forall x l n,
    P x -> count P l n ->
    count P (x::l) (S n)
| count_no : forall x l n,
    ~ P x -> count P l n ->
    count P (x::l) n.

Definition iszero : nat -> Prop.
  intros n. exact (n = 0).
Defined."""),
    P(f"{B('注意')}：关系本身不要求能判定 {M('P x')}；但构造具体证据时必须给出 {M('P x')} 或 {M('~P x')}。若要计算计数，需 {M('P:nat->bool')} 或 decidability。", "danger"),
    H1("2  ProofView 与常用 tactics"),
    small_table([
        ["目标/假设", "最直接动作"],
        [M("P -> Q / forall x,Q"), M("intros HP x")],
        [M("P /\\ Q"), M("split") + "；假设则 " + M("destruct H as [HP HQ]")],
        [M("P \\/ Q"), M("left/right") + "；假设则 " + M("destruct H as [HP|HQ]") + "（产生两目标）"],
        [M("exists x,P"), M("exists witness") + "；假设则 " + M("destruct H as [x HP]")],
        [M("False"), "找矛盾；有 " + M("H:False") + " 时 " + M("destruct H")],
        [M("~P"), M("unfold not; intros HP") + "，目标变 " + M("False")],
        [M("P <-> Q"), M("split") + " 后分别证明两个方向"],
    ], [20 * mm, COL_W - 20 * mm]),
    H2("apply / exact / rewrite / inversion"),
    bullet([
        f"{M('exact H')}：目标与 {M('H')} 类型必须可转换相同。",
        f"{M('apply H')}：把目标与 {M('H')} 的结论统一，前提变子目标；方向不合时用 {M('apply ... in Hx')}。",
        f"{M('rewrite H')}：左到右替换；{M('rewrite <- H')}：右到左。可改写目标内部，因此常在 {M('apply H')} 无法直接匹配时成功。",
        f"{M('destruct')}：按构造子分类，不自动利用索引等式；{M('inversion H')}：分类 + 排除不可能构造子 + 注入索引等式。",
        f"{M('discriminate H')}：不同构造子不相等，如 {M('0=S n')}；{M('injection H as E')}：同一构造子相等推出参数相等，如 {M('S m=S n -> m=n')}。",
        f"{M('subst x')}：用等式消去变量；{M('simpl in *')} / {M('unfold d in H')}；算术优先 {M('lia')}。",
    ]),
    H2("常见证明骨架"),
    C("""(* 关系确定性 *)
intros x y1 y2 H1.
generalize dependent y2.
induction H1; intros y2 H2;
  inversion H2; subst; try discriminate;
  try reflexivity; eauto.

(* 列表/递归函数 *)
induction l as [|x l IH]; simpl.
- reflexivity.
- rewrite IH. ..."""),
    H1("3  证明对象与构造性逻辑"),
    H2("Curry-Howard 对应"),
    small_table([
        ["命题", "证明对象"],
        [M("P -> Q"), M("fun hp:P => ... : Q")],
        [M("forall x:A, P x"), M("fun x:A => ...")],
        [M("P /\\ Q"), M("conj p q")],
        [M("P \\/ Q"), M("or_introl p / or_intror q")],
        [M("exists x,P x"), M("ex_intro P witness proof")],
        [M("x=x"), M("eq_refl x")],
        [M("False"), "无构造子；" + M("False_rect") + " 可爆炸"],
    ], [19 * mm, COL_W - 19 * mm]),
    H2("回忆卷：哪些项可构造"),
    C("""Definition t1 : Prop -> Prop := fun P => P.
Definition t2 : forall X:Type, X -> X -> X :=
  fun X x _ => x.
(* forall X Y, X -> Y：无（不能凭空造 Y） *)
Definition t4 : 1=1 /\\ 1+2=2+1 :=
  conj (eq_refl 1) (eq_refl 3).
(* t5 中 c 的类型：1 = 0 *)
(* forall P, ~~P -> P：构造逻辑中无；
   等价于双重否定消去，需要经典公理。 *)"""),
    P(f"{B('Defined vs Qed')}：{M('Defined')} 透明、可计算；{M('Qed')} 不透明。{M('Theorem/Lemma/Example/Definition')} 对逻辑强度无区别，主要是命名意图。"),
    H2("经典逻辑不可偷用"),
    P(f"一般不能证明 {M('P \\/ ~P')}、{M('~~P -> P')}、{M('~(forall x,P x) -> exists x,~P x')}。可证明：{M('(exists x,~P x) -> ~(forall x,P x)')} 与 {M('(forall x,P x) -> ~(exists x,~P x)')}。"),
    H1("4  LF 高频定义/性质"),
    H2("函数、列表、多态"),
    bullet([
        f"{M('map f (l1++l2)=map f l1++map f l2')}；{M('rev (l1++l2)=rev l2++rev l1')}；{M('rev (rev l)=l')}。",
        f"{M('fold')} 是列表消去器；{M('filter')} 依赖布尔判定；{M('In x []=False')}，{M('In x (h::t)=h=x \\/ In x t')}。",
        f"函数相等通常需外延公理：{M('functional_extensionality : (forall x,f x=g x)->f=g')}。",
        f"map 更新：{M('t_update_eq')}、{M('t_update_neq')}、{M('t_update_shadow')}、{M('t_update_permute')}、{M('t_update_same')}。",
    ]),
    H2("关系性质（定义务必会写）"),
    C("""Definition reflexive R := forall x, R x x.
Definition symmetric R := forall x y, R x y -> R y x.
Definition antisymmetric R :=
  forall x y, R x y -> R y x -> x=y.
Definition transitive R :=
  forall x y z, R x y -> R y z -> R x z.
Definition deterministic R :=
  forall x y1 y2, R x y1 -> R x y2 -> y1=y2.
Definition normal_form R t := ~ exists t', R t t'.
Definition normalizing R := forall t, exists t', multi R t t' /\\ normal_form R t'."""),
    H2("多步闭包"),
    C("""Inductive multi {X} (R:X->X->Prop) : X->X->Prop :=
| multi_refl : forall x, multi R x x
| multi_step : forall x y z,
    R x y -> multi R y z -> multi R x z.
(* 高频：multi_trans；单步嵌入 multi；congruence lifting *)"""),
    H1("5  Imp：语义、栈机、Break/Continue"),
    H2("大步语义规则"),
    C("""E_Skip: st =[skip]=> st
E_Asgn: aeval st a=n ->
        st =[X:=a]=> (X!->n;st)
E_Seq: st=[c1]=>st' -> st'=[c2]=>st'' ->
       st=[c1;c2]=>st''
E_IfTrue/False: beval st b=true/false + 对应分支
E_WhileFalse: beval st b=false -> 结果 st
E_WhileTrue: b=true -> body 到 st' ->
             while 从 st' 到 st'' -> 结果 st''"""),
    P(f"{B('确定性')}证明：对第一棵求值推导归纳，对第二棵 {M('inversion')}；条件真假冲突用 {M('rewrite ... in ...; discriminate')}；序列/循环用 IH 对齐中间状态。"),
    H2("栈机：函数版 + 关系版模板"),
    C("""Fixpoint s_execute prog stack :=
 match prog,stack with
 | [], _ => Some stack
 | SPush n::p, s => s_execute p (n::s)
 | SPlus::p, n1::n2::s =>
     s_execute p ((n1+n2)::s)
 | _,_ => None
 end.

Inductive cstep : list sinstr -> list nat -> list nat -> Prop :=
| CS_Push : forall n p s, cstep (SPush n::p) s (n::s)
| CS_Plus : forall p n1 n2 s,
    cstep (SPlus::p) (n1::n2::s) ((n1+n2)::s).

Inductive bstep : list sinstr -> list nat -> list nat -> Prop :=
| BS_Nil : forall s, bstep [] s s
| BS_Cons : forall i p s s1 s2,
    cstep (i::p) s s1 -> bstep p s1 s2 ->
    bstep (i::p) s s2."""),
    H2("Break + Continue 信号"),
    P(f"结果类型建议 {M('Normal | Break | Continue')}。关键是：{B('序列传播信号')}，{B('while 消耗 Break/Continue 并对外返回 Normal')}。"),
    C("""continue / st => st / Continue
break    / st => st / Break

c1/st => st'/Normal; c2/st' => st''/r
-------------------------------------- SeqNormal
c1;c2/st => st''/r

c1/st => st'/Break(or Continue)
-------------------------------------- SeqStop
c1;c2/st => st'/same signal

b=false  => while ... / st => st/Normal
b=true; body=>st'/Break
  => while ... / st => st'/Normal
b=true; body=>st'/Normal(or Continue);
  while/st' => st''/Normal
  => while/st => st''/Normal"""),
    H1("6  Hoare Logic / WP / 不变式"),
    H2("有效三元组与核心规则"),
    C("""Assertion := state -> Prop
valid {{P}} c {{Q}} :=
 forall st st', st=[c]=>st' -> P st -> Q st'

{{P}} skip {{P}}
{{Q[X|->a]}} X:=a {{Q}}
{{P}} c1 {{R}}  {{R}} c2 {{Q}}
------------------------------- Seq
{{P}} c1;c2 {{Q}}

{{P /\\ b}} c1 {{Q}}  {{P /\\ ~b}} c2 {{Q}}
------------------------------------------- If
{{P}} if b then c1 else c2 end {{Q}}

{{I /\\ b}} body {{I}}
------------------------------------------- While
{{I}} while b do body end {{I /\\ ~b}}"""),
    P(f"{B('Consequence 方向')}：前置可加强 {M('P -> P′')}；后置可减弱 {M('Q′ -> Q')}。最常见错误是把箭头写反。", "danger"),
    H2("最弱前条件（partial correctness）"),
    C("""wp(skip,Q) = Q
wp(X:=a,Q) = Q[X|->a]
wp(c1;c2,Q) = wp(c1, wp(c2,Q))
wp(if b then c1 else c2,Q)
 = (b /\\ wp(c1,Q)) \\/ (~b /\\ wp(c2,Q))
 = (b -> wp(c1,Q)) /\\ (~b -> wp(c2,Q))

is_wp P c Q :=
  {{P}} c {{Q}} /\\
  forall P', {{P'}} c {{Q}} -> (P' ->> P)."""),
    P(f"{B('while 没有一般有限语法公式')}。用候选不变式 {M('I')}：证明初始前置 {M('P->I')}、保持 {M('{{I/\\b}} body {{I}}')}、退出 {M('I/\\~b->Q')}。若是 total correctness 还必须给良基变元。{M('while true do ... end')} 在 partial correctness 下不终止，因此对任意 Q 的 WP 是 {M('True')}。", "note"),
    H2("找循环不变式的机械方法"),
    bullet([
        f"先从后置条件删掉“只在退出时成立”的部分，保留守恒量。",
        f"把被循环修改的量用初值参数表达，如 {M('X+Y=m+n')}、{M('Y=m-X')}、{M('Z=X*Y')}。",
        f"补范围条件以供退出条件推出 Q，如 {M('0<=X<=m')}。",
        f"逐条做三件事：初始化成立；{M('I /\\ b')} 经 body 恢复 I；{M('I /\\ ~b')} 推出 Q。",
    ]),
    P(f"回忆卷交换程序可用：{M('min X Y=min m n /\\ max X Y=max m n /\\ (Z=0 \\/ (Z<>0 /\\ X<=Y))')}。交换保持 min/max；退出时得到有序，故 {M('X=min m n /\\ Y=max m n')}。", "good"),
    H2("Assume 的编码、正确性、完备性"),
    C("""assume b ≡ if b then skip
           else while true do skip end

规则：{{P}} assume b {{P /\\ b}}

Soundness：对 derivable 推导归纳；Assume 情况由语义知
只有 b=true 才终止，故 P /\\ b。

Completeness（只看 assume）：
若 valid {{P}} assume b {{Q}}，
则证明 P /\\ b ->> Q（从任意满足 P,b 的 st，
构造 assume 的终止求值并应用 validity）；
再由基本 Assume 规则 + consequence_post 得结论。"""),
]

story += [
    NextPageTemplate("back"),
    PageBreak(),
    P("PLF 类型系统与元理论", "title"),
    P("背面优先：STLC、substitution、progress/preservation、subtyping、typechecking、references", "subtitle"),
    H1("7  Small-step / 类型安全总图"),
    H2("值、正规形、卡住"),
    C("""normal_form R t := ~ exists t', R t t'
stuck t := normal_form step t /\\ ~ value t
progress:  |-- t:T -> value t \\/ exists t', t-->t'
preservation: |-- t:T -> t-->t' -> |-- t':T
soundness: |-- t:T -> t-->*t' -> ~stuck t'
             = preservation* + progress"""),
    P(f"{B('canonical forms')} 把“有类型的值”变成具体构造子：{M('v:Bool -> v=true \\/ v=false')}；{M('v:T1->T2 -> exists x t, v=\\x:T1,t')}；Nat/Pair/Ref 同理。Progress 的关键分支都靠它。"),
    H2("规则增删对性质的影响（保证层面）"),
    small_table([
        ["改动", "Progress", "Preservation", "Type unique", "Determinism"],
        ["删 eval rule", "可能坏", "保持", "不变", "保持"],
        ["加 eval rule", "保持", "可能坏", "不变", "可能坏"],
        ["删 typing rule", "保持", "可能坏", "保持", "不变"],
        ["加 typing rule", "可能坏", "可能坏", "可能坏", "不变"],
    ], [14 * mm, 13 * mm, 15 * mm, 14 * mm, COL_W - 56 * mm], font=4.65),
    P(f"{B('理由口诀')}：Progress 量化“typed 项有 step/value”；Preservation 量化“每个 step 保类型”；Uniqueness 只看 typing；Determinism 只看 eval。删规则缩小关系，加规则扩大关系。", "note"),
    H1("8  STLC：语法、替换、求值、类型"),
    H2("核心定义"),
    C("""Types T ::= Bool | T -> T
Terms t ::= x | \\x:T,t | t t | true | false
          | if t then t else t
Values v ::= \\x:T,t | true | false

[x:=s]x=s; [x:=s]y=y (x<>y)
[x:=s](\\x:T,t)=\\x:T,t
[x:=s](\\y:T,t)=\\y:T,[x:=s]t (x<>y)
[x:=s](t1 t2)=([x:=s]t1) ([x:=s]t2)

(\\x:T,t) v --> [x:=v]t               ST_AppAbs
t1-->t1' => t1 t2 --> t1' t2          ST_App1
value v1; t2-->t2' => v1 t2-->v1 t2'  ST_App2"""),
    H2("Typing rules"),
    C("""Gamma x = T
------------- T_Var
Gamma |- x:T

x:T1;Gamma |- t2:T2
----------------------------- T_Abs
Gamma |- \\x:T1,t2 : T1->T2

Gamma|-t1:T1->T2   Gamma|-t2:T1
-------------------------------- T_App
Gamma|-t1 t2:T2

Gamma|-t1:Bool Gamma|-t2:T Gamma|-t3:T
--------------------------------------- T_If
Gamma|-if t1 then t2 else t3:T"""),
    P(f"{B('求值顺序')}为 call-by-value、左到右；抽象体内部不约简。替换遇到同名 binder 必须停止。书中简单 substitution 只在代入闭项时安全，避免变量捕获。", "danger"),
    H1("9  Weakening / Substitution / Preservation"),
    H2("三大技术引理"),
    C("""context_invariance:
 (forall x, appears_free_in x t -> Gamma x=Gamma' x) ->
 Gamma|-t:T -> Gamma'|-t:T

weakening:
 includedin Gamma Gamma' ->
 Gamma|-t:T -> Gamma'|-t:T

weakening_empty:
 empty|-v:U -> Gamma|-v:U

substitution_preserves_typing:
 x|->U;Gamma |- t:T ->
 empty |- v:U ->
 Gamma |- [x:=v]t:T"""),
    H2("替换引理证明必须会的两个分支"),
    C("""induction t; inversion Htyping; subst; simpl; eauto.

(* t = variable y *)
destruct (eqb_spec x y); subst.
- rewrite update_eq in Hlookup.
  injection Hlookup; subst.
  apply weakening_empty; assumption.
- apply T_Var.
  rewrite update_neq in Hlookup; auto.

(* t = \\y:S,t0 *)
destruct (eqb_spec x y); subst; apply T_Abs.
- rewrite update_shadow in Hbody; exact Hbody.
- apply IHt.
  rewrite update_permute; auto."""),
    P(f"{B('Preservation 的 β 分支')}：从应用 typing inversion 得到 body 在 {M('x:T1;empty')} 下有 T2、参数 v 在 empty 下有 T1，然后直接套 substitution lemma。其余 congruence 分支套 IH。"),
    H2("Progress 标准骨架"),
    C("""induction Htyping; eauto.
(* application *)
destruct IHfun as [Vf|[t1' S1]];
destruct IHarg as [Va|[t2' S2]].
- canonical_forms_fun ... Vf; subst; eauto.
- right; eexists; apply ST_App2; eauto.
- right; eexists; apply ST_App1; eauto.
(* if *)
destruct IHguard as [V|[g' S]].
- canonical_forms_bool ... V; destruct ...; subst; eauto.
- right; eexists; eauto."""),
    H1("10  MoreSTLC：难记扩展"),
    small_table([
        ["构造", "value / step / typing 核心"],
        ["Pair", M("(v1,v2)") + "；先左后右；" + M("t1:T1,t2:T2 => (t1,t2):T1*T2")],
        ["fst/snd", M("(v1,v2).fst-->v1") + "；若 " + M("t:T1*T2") + " 则投影相应类型"],
        ["let", M("let x=v in t --> [x:=v]t") + "；" + M("t1:T1, x:T1;G|-t2:T2")],
        ["Unit", M("unit:Unit") + "，唯一值"],
        ["Sum", M("inl T2 v / inr T1 v") + "；case 分支同一结果类型"],
        ["List", M("nil T / cons v1 v2") + "；case nil/cons 分支同一类型"],
        ["fix", M("fix (\\x:T,t) --> [x:=fix (\\x:T,t)]t") + "；若 " + M("t:T->T") + " 则 " + M("fix t:T")],
        ["Record", "字段逐个求值；投影标签；类型按标签匹配"],
    ], [12 * mm, COL_W - 12 * mm], font=4.72),
    P(f"{B('fixpoint 易错')}：{M('fix t')} 不是值；先把 t 化成抽象，再自展开。Typing 必须是 {M('T->T')} 的同型输入输出，不能是任意箭头。"),
    H1("11  Subtyping"),
    H2("规则与方差"),
    C("""S <: S                 S <: Top
S <: U, U <: T  => S <: T
S1<:T1, S2<:T2 => S1*S2 <: T1*T2

T1 <: S1     S2 <: T2
---------------------- S_Arrow
S1 -> S2 <: T1 -> T2
(* 参数逆变，结果协变 *)

Gamma|-t:S   S<:T
----------------- T_Sub
Gamma|-t:T"""),
    bullet([
        f"Record width：字段更多的是子类型；depth：同名字段类型可取子类型；permutation：字段顺序无关（视本卷具体定义）。",
        f"Function 口诀：能接受更广的参数、返回更具体的结果，类型更具体。",
        f"{M('Student <: Person')} 时：{M('Person->Student <: Student->Person')}。",
        f"加 subsumption 后类型通常不唯一；改为 {B('最小类型 / principal type')} 或证明唯一性 up to subtyping。",
    ]),
    H2("子类型元理论常用引理"),
    C("""subtype_refl / subtype_trans
typing_inversion_abs:
 Gamma|-\\x:S1,t2:T ->
 exists T2, T1->T2 <: T /\\ x:S1;Gamma|-t2:T2

canonical_forms_of_arrow_types:
 empty|-v:T1->T2 -> value v ->
 exists x S t, v=\\x:S,t

substitution_preserves_typing:
 x:U;Gamma|-t:T -> empty|-v:U ->
 Gamma|-[x:=v]t:T
(* β 情况常需 narrowing + transitivity *)"""),
    H1("12  Typechecker：sound / complete"),
    C("""Fixpoint eqb_ty T1 T2 : bool := ...
eqb_ty_refl: eqb_ty T T = true
eqb_ty__eq: eqb_ty T1 T2=true -> T1=T2

Fixpoint type_check Gamma t : option ty :=
 match t with
 | x => Gamma x
 | \\x:T1,t2 =>
     match type_check (x|->T1;Gamma) t2 with
     | Some T2 => Some (T1->T2) | None=>None end
 | t1 t2 =>
     match type_check Gamma t1, type_check Gamma t2 with
     | Some (T1->T2), Some T1' =>
         if eqb_ty T1 T1' then Some T2 else None
     | _,_ => None end
 | ...
 end.

Sound: type_check G t=Some T -> G|-t:T
Complete: G|-t:T -> type_check G t=Some T"""),
    P(f"Sound 通常对 t 归纳、拆解所有 option/eqb；Complete 对 typing 推导归纳，并用 {M('eqb_ty_refl')}。无 subtyping 的 STLC 可由 checker 推出 {M('uniqueness_of_types')}。"),
    H1("13  Equivalence / Optimization / Normalization"),
    H2("行为等价与变换正确"),
    C("""aequiv a1 a2 := forall st, aeval st a1=aeval st a2
bequiv b1 b2 := forall st, beval st b1=beval st b2
cequiv c1 c2 :=
 forall st st', (st=[c1]=>st' <-> st=[c2]=>st')

atrans_sound f := forall a, aequiv a (f a)
btrans_sound f := forall b, bequiv b (f b)
ctrans_sound f := forall c, cequiv c (f c)

loop_unrolling:
 while b do c end
 ~= if b then (c; while b do c end) else skip end"""),
    P(f"证明程序不等价：给一个初始状态和一个可达终态，使一边能到而另一边不能到；非终止性常用“若有大步推导则对推导归纳得到矛盾”。"),
    H2("Normalization 关键词"),
    bullet([
        f"{B('normalizing')}：每个项都能多步到某正规形；{B('strongly normalizing')}：不存在无限约简链。",
        f"STLC 强规范化证明常用 logical relations / reducibility：按类型定义“可归约项集合”，证明 fundamental lemma，再推出闭良类型项规范化。",
        f"有 general recursion 的 {M('fix')} 或 references 可编码发散，故不再强规范化，但仍可保持 type safety。",
    ]),
    H1("14  References / Store"),
    H2("语法、求值、类型"),
    C("""T ::= ... | Unit | Ref T
t ::= ... | unit | ref t | !t | t:=t | loc l
v ::= ... | unit | loc l
store := list tm
lookup l st := nth l st unit

ref v / st --> loc |st| / (st ++ [v])
!(loc l) / st --> lookup l st / st       (l<|st|)
loc l := v / st --> unit / replace l v st

Gamma/ST|-t:T
---------------- T_Ref
Gamma/ST|-ref t:Ref T
Gamma/ST|-t:Ref T => Gamma/ST|-!t:T
Gamma/ST|-t1:Ref T, t2:T => t1:=t2:Unit
l<|ST| => Gamma/ST|-loc l : Ref (ST[l])"""),
    H2("Store typing 与正确 Preservation"),
    C("""store_well_typed ST st :=
 length ST=length st /\\
 forall l<length st,
   empty/ST |- lookup l st : ST[l]

extends ST' ST := ST' 在尾部扩展 ST

preservation:
 empty/ST|-t:T ->
 store_well_typed ST st ->
 t/st --> t'/st' ->
 exists ST',
   extends ST' ST /\\
   empty/ST'|-t':T /\\
   store_well_typed ST' st'."""),
    P(f"{B('为什么必须扩展 ST')}：{M('ref v')} 分配新位置，store 长度增加，旧 ST 无法给新 {M('loc |st|')} 定型。赋值不扩展长度；allocation 才扩展。"),
    H2("回忆卷：构造 heap/store 的方法"),
    bullet([
        f"分配顺序决定 location：空 store 中第一次 {M('ref v0')} 得 {M('loc 0')}，第二次得 {M('loc 1')}。",
        f"共享/alias：两个闭包或字段捕获同一个 ref 变量；不同引用则分别调用两次 {M('ref')}。",
        f"互相引用/环：先分配占位单元，再用 assignment 回填指向对方的 location。",
        f"闭包读取：{M('let r=ref v in (\\x:Unit,!r)')}；两个闭包要共享就都自由出现同一 r。",
    ]),
    H1("15  考场最后检查"),
    P(f"{B('写 Inductive')}：先定参数/索引，再把每条推理规则翻译为构造子；结论必须是正在定义的关系。", "good"),
    P(f"{B('写 semantics')}：列 syntax、values、evaluation contexts/顺序、计算规则；新增控制信号要明确在哪里传播、在哪里被消费。", "good"),
    P(f"{B('写类型安全证明')}：Progress 按 typing derivation + canonical forms；Preservation 按 typing/step inversion，β 分支找 substitution；store 分支找 ST extension。", "good"),
    P(f"{B('写 Hoare/WP')}：赋值倒推 substitution；序列从后往前；while 先写 invariant 三义务；partial correctness 不承诺终止。", "good"),
    P(f"{B('ProofView')}：先看顶层逻辑构造子决定 split/destruct/intros；等式再判断 rewrite、injection、discriminate、inversion。", "good"),
]


def flatten(items):
    for item in items:
        if isinstance(item, list):
            yield from flatten(item)
        else:
            yield item


doc.build(list(flatten(story)))
print(OUT)
