from html import escape
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, NextPageTemplate, PageBreak, PageTemplate,
    Paragraph, Table, TableStyle,
)


ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "output" / "pdf"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "LF_PLF_期末双面CheatSheet_横版.pdf"

FONT = "/Library/Fonts/Arial Unicode.ttf"
MONO = "/System/Library/Fonts/Supplemental/Andale Mono.ttf"
MENLO = "/System/Library/Fonts/Menlo.ttc"
pdfmetrics.registerFont(TTFont("AU2", FONT))
pdfmetrics.registerFont(TTFont("Mono2", MONO))
pdfmetrics.registerFont(TTFont("MenloCode", MENLO, subfontIndex=0))

INK = colors.HexColor("#151A20")
BLUE = colors.HexColor("#164E73")
MUTED = colors.HexColor("#4B5563")
GRID = colors.HexColor("#9AA7B3")
PALE = colors.HexColor("#F4F6F8")
RED = colors.HexColor("#9B1C1C")

styles = {
    "title": ParagraphStyle("title", fontName="AU2", fontSize=12.5, leading=13.5,
                            alignment=TA_CENTER, textColor=INK, spaceAfter=2.0),
    "subtitle": ParagraphStyle("subtitle", fontName="AU2", fontSize=6.1, leading=7.0,
                               alignment=TA_CENTER, textColor=MUTED, spaceAfter=2.5),
    "h1": ParagraphStyle("h1", fontName="AU2", fontSize=8.4, leading=9.1,
                         textColor=BLUE, spaceBefore=2.0, spaceAfter=1.1,
                         keepWithNext=True),
    "h2": ParagraphStyle("h2", fontName="AU2", fontSize=6.95, leading=7.55,
                         textColor=BLUE, spaceBefore=1.4, spaceAfter=0.6,
                         keepWithNext=True),
    "body": ParagraphStyle("body", fontName="AU2", fontSize=5.55, leading=6.2,
                           textColor=INK, alignment=TA_LEFT, spaceAfter=0.75),
    "small": ParagraphStyle("small", fontName="AU2", fontSize=5.1, leading=5.7,
                            textColor=INK, alignment=TA_LEFT, spaceAfter=0.55),
    "code": ParagraphStyle("code", fontName="MenloCode", fontSize=4.55, leading=5.1,
                           textColor=colors.HexColor("#24292F"), backColor=colors.HexColor("#F6F8FA"),
                           borderColor=colors.HexColor("#D0D7DE"), borderWidth=0.3,
                           borderPadding=(1.2, 1.7, 1.2, 1.7),
                           leftIndent=1.0, rightIndent=0.6, spaceBefore=2.2, spaceAfter=1.0),
    "codecompact": ParagraphStyle("codecompact", fontName="MenloCode", fontSize=4.0, leading=4.35,
                                  textColor=colors.HexColor("#24292F"), backColor=colors.HexColor("#F6F8FA"),
                                  borderColor=colors.HexColor("#D0D7DE"), borderWidth=0.3,
                                  borderPadding=(1.0, 1.4, 1.0, 1.4), leftIndent=1.0, rightIndent=0.5,
                                  spaceBefore=1.8, spaceAfter=0.8),
    "warn": ParagraphStyle("warn", fontName="AU2", fontSize=5.4, leading=6.0,
                           textColor=RED, leftIndent=2.0, borderColor=RED,
                           borderWidth=0.35, borderPadding=1.5, spaceAfter=0.8),
}


def P(text, style="body"):
    return Paragraph(text, styles[style])


def H1(text):
    return P("<b>" + escape(text) + "</b>", "h1")


def H2(text):
    return P("<b>" + escape(text) + "</b>", "h2")


KEYWORDS = {
    "Definition", "Fixpoint", "Inductive", "Theorem", "Lemma", "Corollary",
    "Example", "Proof", "Qed", "Defined", "Abort", "forall", "fun", "match",
    "with", "end", "if", "then", "else", "let", "in", "where", "as", "return",
}
TACTICS = {
    "intros", "intro", "induction", "destruct", "inversion", "subst", "simpl",
    "rewrite", "reflexivity", "apply", "eapply", "exact", "assumption", "auto",
    "eauto", "lia", "split", "left", "right", "exists", "constructor", "unfold",
    "generalize", "dependent", "remember", "assert", "specialize", "discriminate",
    "injection", "contradiction", "clear", "rename", "repeat", "try", "solve",
}
TYPES = {
    "Prop", "Type", "nat", "bool", "list", "option", "string", "state", "com",
    "tm", "ty", "Assertion", "relation", "value", "store", "store_ty", "empty",
    "Some", "None", "True", "False",
}
COLORS = {
    "keyword": "#006CBE",
    "tactic": "#AF00DB",
    "type": "#267F99",
    "constructor": "#795E26",
    "comment": "#008000",
    "string": "#A31515",
    "number": "#098658",
    "operator": "#5C2D91",
    "plain": "#24292F",
}


def code_span(text, color="plain", font="MenloCode"):
    safe = escape(text).replace(" ", "&#160;").replace("\t", "&#160;" * 4)
    return f'<font name="{font}" color="{COLORS[color]}">{safe}</font>'


def highlight_code(text):
    out, i, in_comment = [], 0, False
    while i < len(text):
        if text[i] == "\n":
            out.append("<br/>")
            i += 1
            continue
        if in_comment:
            j = text.find("*)", i)
            if j < 0:
                j = text.find("\n", i)
                j = len(text) if j < 0 else j
                chunk = text[i:j]
            else:
                j += 2
                chunk = text[i:j]
                in_comment = False
            out.append(code_span(chunk, "comment", "AU2"))
            i = j
            continue
        if text.startswith("(*", i):
            in_comment = True
            continue
        if text[i] == '"':
            m = re.match(r'"(?:[^"\\]|\\.)*"', text[i:])
            chunk = m.group(0) if m else text[i]
            out.append(code_span(chunk, "string"))
            i += len(chunk)
            continue
        m = re.match(r"[A-Za-z_][A-Za-z0-9_']*", text[i:])
        if m:
            token = m.group(0)
            if token in KEYWORDS:
                kind = "keyword"
            elif token in TACTICS:
                kind = "tactic"
            elif token in TYPES:
                kind = "type"
            elif token[0].isupper() or token.startswith(("ST_", "T_", "E_", "H_")):
                kind = "constructor"
            else:
                kind = "plain"
            out.append(code_span(token, kind))
            i += len(token)
            continue
        m = re.match(r"[0-9]+", text[i:])
        if m:
            token = m.group(0)
            out.append(code_span(token, "number"))
            i += len(token)
            continue
        if ord(text[i]) > 127:
            j = i + 1
            while j < len(text) and text[j] != "\n" and ord(text[j]) > 127:
                j += 1
            out.append(code_span(text[i:j], "plain", "AU2"))
            i = j
            continue
        if text[i] in "-=>:<|/\\+*~":
            out.append(code_span(text[i], "operator"))
        else:
            out.append(code_span(text[i]))
        i += 1
    return "".join(out)


def C(text):
    return P(highlight_code(text), "code")


def CC(text):
    return P(highlight_code(text), "codecompact")


def M(text):
    return '<font name="MenloCode">' + escape(text) + "</font>"


def B(text):
    return "<b>" + escape(text) + "</b>"


def bullets(items, style="body"):
    return [P("• " + x, style) for x in items]


def table(rows, widths, font=5.05, header=True):
    cs = ParagraphStyle("cell2", parent=styles["small"], fontSize=font,
                        leading=font + 0.7, spaceAfter=0)
    data = [[Paragraph(x, cs) for x in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    cmds = [
        ("GRID", (0, 0), (-1, -1), 0.25, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 1.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 1.5),
        ("TOPPADDING", (0, 0), (-1, -1), 1.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.0),
    ]
    if header:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E9EEF2")))
    t.setStyle(TableStyle(cmds))
    return t


PAGE_W, PAGE_H = landscape(A4)
MX, TOP, BOTTOM, GUTTER = 8 * mm, 12.5 * mm, 5.5 * mm, 4 * mm
COL_W = (PAGE_W - 2 * MX - 2 * GUTTER) / 3
FRAME_H = PAGE_H - TOP - BOTTOM
frames = [Frame(MX + i * (COL_W + GUTTER), BOTTOM, COL_W, FRAME_H,
                leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
                id=f"c{i}") for i in range(3)]


def furniture(canvas, doc, side):
    canvas.saveState()
    canvas.setFont("AU2", 5.7)
    canvas.setFillColor(MUTED)
    canvas.drawString(MX, PAGE_H - 6 * mm, f"Software Foundations 期末速查｜{side}")
    canvas.drawRightString(PAGE_W - MX, PAGE_H - 6 * mm, "A4 横向双面｜LF + PLF")
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.35)
    canvas.line(MX, PAGE_H - 7.7 * mm, PAGE_W - MX, PAGE_H - 7.7 * mm)
    canvas.setFont("AU2", 4.8)
    canvas.drawCentredString(PAGE_W / 2, 3.2 * mm, f"{doc.page} / 2")
    canvas.restoreState()


doc = BaseDocTemplate(str(OUT), pagesize=(PAGE_W, PAGE_H), title="LF PLF 期末横版双面 Cheat Sheet")
doc.addPageTemplates([
    PageTemplate("front", frames, onPage=lambda c, d: furniture(c, d, "正面：LF / Imp / Hoare")),
    PageTemplate("back", frames, onPage=lambda c, d: furniture(c, d, "背面：STLC / 元理论 / References")),
])

S = []
S += [
    H1("1  Fixpoint / Inductive / 归纳证明模板"),
    H2("结构递归与归纳关系"),
    C("""Fixpoint f (x:A) : B :=
  match x with
  | C0 => b0
  | C1 x' y => ... f x' ...  (* x' 必须是 x 的结构子项 *)
  end.

Inductive R : A -> B -> Prop :=
| R_base : ... -> R a0 b0
| R_step : forall a b c, R a b -> ... -> R a c."""),
    P(f"函数归纳通常对{B('输入数据')}；语义、闭包、typing 等定理通常对{B('推导证据')}归纳。若 IH 缺少后来才引入的变量，先 {M('generalize dependent y')}。"),
    H2("经典模板 A：列表结合律"),
    C("""Theorem app_assoc : forall X (l1 l2 l3:list X),
  l1 ++ l2 ++ l3 = (l1 ++ l2) ++ l3.
Proof.
  intros X l1 l2 l3. induction l1 as [|x l1 IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.
(* 选归纳对象：递归定义 ++ 检查第一个参数，所以 induction l1 *)"""),
    H2("经典模板 B：rev_involutive 的辅助引理链"),
    CC("""Lemma rev_app_distr : rev(l1++l2)=rev l2++rev l1.
Proof. induction l1; simpl; [rewrite app_nil_r|rewrite IHl1,app_assoc]; reflexivity. Qed.
Theorem rev_involutive : forall l, rev(rev l)=l.
Proof. induction l; simpl; [reflexivity|rewrite rev_app_distr; simpl; rewrite IHl; reflexivity]. Qed.
(* 卡住时，先证递归函数穿过 append 的辅助引理。 *)"""),
    H2("经典模板 C：对归纳命题的 inversion"),
    C("""Theorem ev_minus2 : forall n, ev n -> ev (pred (pred n)).
Proof.
  intros n H. inversion H; subst.
  - apply ev_0.
  - assumption.
Qed.
(* inversion 利用索引 n 排除不可能构造，并提取构造参数。 *)"""),
    H1("ProofView / ProofObjects 填空速查"),
    CC("""H:A/\\B -> destruct H as [HA HB].
H:A\\/B -> destruct H as [HA|HB].  (* 两个目标 *)
H:False -> destruct H.              (* 直接关闭 *)
H:0=2 -> discriminate H. / inversion H.
H:m=n -> subst. / rewrite H. / rewrite <- H.
H:S m=S n -> injection H as Hmn.    (* 得 m=n *)
H:m=n, goal n=m -> rewrite <- H; reflexivity. (* apply H 方向不合 *)

Definition t1 : Prop->Prop := fun P=>P.
Definition t2 : forall X:Type, X->(X->X) := fun X x _=>x.
(* forall X Y, X->Y：无；不能凭空构造任意 Y。 *)
Definition t4 : 1=1 /\\ 1+2=2+1 := conj (eq_refl 1) eq_refl.
Definition t5 : 1<>0. Proof. intros H; discriminate H. Defined.
(* forall P, ~~P->P：构造逻辑中无，除非加入 classical axioms。 *)"""),
    H1("count：Prop predicate 的归纳定义"),
    CC("""Inductive count (P:nat->Prop) : list nat -> nat -> Prop :=
| count_nil : count P [] 0
| count_cons_yes : forall x xs n,
    P x -> count P xs n -> count P (x::xs) (S n)
| count_cons_no : forall x xs n,
    ~P x -> count P xs n -> count P (x::xs) n.

Definition iszero : nat -> Prop.
Proof. intro n. exact (n=0). Defined.
(* 不能写 if P x：P x 是 Prop，未必可判定。 *)"""),
    H1("2  Maps：定义、定理内容、证明模板"),
    CC("""Definition total_map A := string -> A.
Definition t_empty v := fun _ => v.
Definition t_update m x v :=
  fun x' => if String.eqb x x' then v else m x'.
Definition partial_map A := total_map (option A).
Definition empty := t_empty None.
Definition update m x v := t_update m x (Some v)."""),
    table([
        ["定理", "精确内容 / 用途"],
        [M("t_update_eq"), M("(x !-> v ; m) x = v")],
        [M("t_update_neq"), M("x1<>x2 -> (x1!->v;m) x2 = m x2")],
        [M("t_update_shadow"), M("(x!->v2;x!->v1;m)=(x!->v2;m)")],
        [M("t_update_same"), M("(x!->m x;m)=m")],
        [M("t_update_permute"), M("x2<>x1 -> (x1!->v1;x2!->v2;m)=(x2!->v2;x1!->v1;m)")],
        [M("update_*"), "partial map 对应版本，值自动包 " + M("Some")],
    ], [31 * mm, COL_W - 31 * mm], font=4.85),
    H2("函数 map 相等证明模板"),
    CC("""apply functional_extensionality. intros x0.
unfold t_update.
destruct (String.eqb_spec x x0); subst; simpl.
- ...  (* 查询点就是更新点 *)
- ...  (* 查询其他点，退回旧 map *)

(* permute 的冲突分支：x1=x0 且 x2=x0，与 x2<>x1 矛盾。 *)"""),
    H1("3  关系性质与 multi 多步闭包"),
    C("""relation X := X -> X -> Prop
deterministic R := forall x y1 y2, R x y1 -> R x y2 -> y1=y2
normal_form R t := ~ exists t', R t t'
normal_form_of R t t' := multi R t t' /\\ normal_form R t'

Inductive multi R : X -> X -> Prop :=
| multi_refl : forall x, multi R x x
| multi_step : forall x y z, R x y -> multi R y z -> multi R x z."""),
    H2("multi_R 与 multi_trans（必须会默写）"),
    C("""Theorem multi_R : R x y -> multi R x y.
Proof. intro H. eapply multi_step; [exact H|apply multi_refl]. Qed.

Theorem multi_trans : multi R x y -> multi R y z -> multi R x z.
Proof.
  intros Hxy Hyz. induction Hxy.
  - exact Hyz.
  - eapply multi_step; eauto.
Qed.
(* 对第一段路径归纳：零步直接返回第二段；一步+余路径重建 multi_step。 *)"""),
    H2("上下文 congruence 的多步提升"),
    C("""Lemma multistep_congr :
  t -->* t' -> C[t] -->* C[t'].
Proof.
  intro H. induction H.
  - apply multi_refl.
  - eapply multi_step.
    + apply step_congr. exact H.
    + exact IHmulti.
Qed.

(* 具体计算链 *)
eapply multi_step. { apply one_step_rule. }
eapply multi_step. { apply one_step_rule. }
apply multi_refl.  (* 或最后一步 apply multi_R *)"""),
    H1("4  Imp 大步语义：完整规则与经典证明"),
    C("""Inductive ceval : com -> state -> state -> Prop :=
| E_Skip : forall st,
    st =[ skip ]=> st
| E_Asgn : forall st a n x,
    aeval st a = n ->
    st =[ x := a ]=> (x !-> n ; st)
| E_Seq : forall c1 c2 st st' st'',
    st =[c1]=> st' -> st' =[c2]=> st'' ->
    st =[c1;c2]=> st''
| E_IfTrue : forall st st' b c1 c2,
    beval st b = true -> st =[c1]=> st' ->
    st =[if b then c1 else c2 end]=> st'
| E_IfFalse : forall st st' b c1 c2,
    beval st b = false -> st =[c2]=> st' ->
    st =[if b then c1 else c2 end]=> st'
| E_WhileFalse : forall b st c,
    beval st b = false -> st =[while b do c end]=> st
| E_WhileTrue : forall st st' st'' b c,
    beval st b = true -> st =[c]=> st' ->
    st' =[while b do c end]=> st'' ->
    st =[while b do c end]=> st''."""),
    P(f"大步关系只描述{B('终止运行')}。循环无有限推导即表示发散；因此无法仅靠大步语义区分“卡住”和“无限运行”。中间状态存在于 {M('E_Seq')}、{M('E_WhileTrue')} 的构造参数中。"),
    H2("模板：构造具体求值推导"),
    C("""apply E_Seq with (x !-> n ; st).
- apply E_Asgn. reflexivity.
- apply E_IfTrue.
  + reflexivity.                 (* guard *)
  + apply E_Asgn. reflexivity.  (* chosen branch *)
(* 目标形状决定最后一条规则；序列必须显式给中间状态。 *)"""),
    H2("栈机专门规则：cstep / bstep"),
    CC("""sinstr ::= SPush n | SPlus
CS_Push: cstep (SPush n::p) s (n::s)
CS_Plus: cstep (SPlus::p) (n1::n2::s) ((n1+n2)::s)

BS_Nil:  bstep [] s s
CS: cstep (i::p) s s1    BS: bstep p s1 s2
------------------------------------------------ BS_Cons
              bstep (i::p) s s2

证明链：重复 eapply BS_Cons；单步选 CS_Push/CS_Plus；末尾 apply BS_Nil。"""),
    H2("模板：ceval_deterministic"),
    C("""Theorem ceval_deterministic :
  st=[c]=>st1 -> st=[c]=>st2 -> st1=st2.
Proof.
  intros H1. generalize dependent st2.
  induction H1; intros st2 H2; inversion H2; subst.
  - reflexivity.  (* skip/asgn *)
  - rewrite (IHH1_1 _ Hprem1) in *; eauto.  (* seq *)
  - eauto.       (* 同分支 if / while *)
  - rewrite Hguard in Hguard'; discriminate. (* true/false 冲突 *)
Qed.
(* 对第一棵 derivation 归纳，第二棵 inversion；IH 对齐中间状态。 *)"""),
    H2("Break / Continue：完整形式规则"),
    CC("""result ::= N | B | C       judgment: c / st ==> st' / r
skip/st=>st/N   break/st=>st/B   continue/st=>st/C
aeval st a=n ------------------------------------------ Asgn
             (x:=a)/st => (x!->n;st)/N
c1/st=>st1/N  c2/st1=>st2/r -------------------------- SeqN
                    (c1;c2)/st=>st2/r
c1/st=>st1/B ---------------- SeqB   c1/st=>st1/C ---------------- SeqC
(c1;c2)/st=>st1/B                       (c1;c2)/st=>st1/C
beval st b=true  c1/st=>st'/r ------------------------- IfT
 if b then c1 else c2 end/st=>st'/r    (* false 对称，执行 c2 *)
beval st b=false -------------------------------------- WhileF
 while b do c end/st=>st/N
b=true  c/st=>st1/B ---------------------------------- WhileB
 while b do c end/st=>st1/N
b=true c/st=>st1/N  while b do c end/st1=>st2/N ------- WhileN
                    while b do c end/st=>st2/N
b=true c/st=>st1/C  while b do c end/st1=>st2/N ------- WhileC
                    while b do c end/st=>st2/N
(* seq 传播 B/C；while 消耗 B/C，对外恒为 N。 *)"""),
    H1("5  Hoare Logic：完整定义、WP、Assume"),
    C("""Definition Assertion := state -> Prop.
Definition valid_hoare_triple (P:Assertion) (c:com) (Q:Assertion) : Prop :=
  forall st st', st =[c]=> st' -> P st -> Q st'.

Definition assertion_sub X a P : Assertion :=
  fun st => P (X !-> aeval st a ; st).

Definition assert_implies P Q := forall st, P st -> Q st.

Definition is_wp P c Q :=
  {{P}} c {{Q}} /\\
  forall P', {{P'}} c {{Q}} -> (P' ->> P).

(* HoareAsLogic 中语义 weakest precondition *)
Definition wp (c:com) (Q:Assertion) : Assertion :=
  fun st => forall st', st =[c]=> st' -> Q st'."""),
    H2("核心规则（方向不能错）"),
    C("""{{P}} skip {{P}}
{{Q[X|->a]}} X:=a {{Q}}
{{P}}c1{{R}} -> {{R}}c2{{Q}} -> {{P}}c1;c2{{Q}}
{{P/\\b}}c1{{Q}} -> {{P/\\~b}}c2{{Q}} -> {{P}}if b then c1 else c2{{Q}}
{{I/\\b}}body{{I}} -> {{I}}while b do body end{{I/\\~b}}
{{P'}}c{{Q'}} -> (P ->> P') -> (Q' ->> Q) -> {{P}}c{{Q}}
(* 前置加强，后置减弱 *)"""),
    H2("WP 计算规则与 while 的语义点"),
    CC("""wp(skip,Q) = Q
wp(X:=a,Q) = Q[X|->a]
wp(c1;c2,Q) = wp(c1, wp(c2,Q))
wp(if b then c1 else c2,Q)
 = (b -> wp(c1,Q)) /\\ (~b -> wp(c2,Q))

(* while 无一般可计算闭式；给 invariant I，检查： *)
P ->> I
I /\\ b ->> wp body I
I /\\ ~b ->> Q
(* partial correctness：while true do skip end 没有终止推导，
   所以对任意 Q，wp 都 vacuously True。 *)"""),
    H2("循环不变式：现场构造模板"),
    CC("""找 I：保留初始守恒量（和/积/permutation）；body 每分支后恢复；I+退出条件推出 post。

(* min/max 交换循环 *)
I := (Z=0 /\\ ((X=m /\\ Y=n) \\/ (X=n /\\ Y=m)))
     \\/ (Z<>0 /\\ X=min m n /\\ Y=max m n).
(* swap 保持 permutation；不 swap 表示 X<=Y，再令 Z=1，得到已排序。 *)"""),
    H2("经典证明：wp_is_precondition / wp_is_weakest"),
    C("""Theorem wp_is_precondition : forall c Q, {{wp c Q}} c {{Q}}.
Proof. unfold valid_hoare_triple, wp. eauto. Qed.

Theorem wp_is_weakest : forall c Q P',
  {{P'}} c {{Q}} -> P' ->> wp c Q.
Proof.
  unfold valid_hoare_triple, assert_implies, wp.
  intros c Q P' H st HP st' Heval.
  eapply H; eauto.
Qed.

Theorem hoare_asgn_weakest : forall Q X a,
  is_wp (Q[X|->a]) (X:=a) Q.
Proof.
  intros; split; [apply hoare_asgn|].
  intros P' H st HP. unfold valid_hoare_triple in H.
  eapply H; [apply E_Asgn; reflexivity|exact HP].
Qed."""),
    H2("Assume：语义、规则、soundness/completeness 模板"),
    C("""(* assume b：b=true 时正常结束；b=false 时没有求值推导 *)
E_Assume : beval st b=true -> st =[assume b]=> st

H_Assume : derivable P (assume b)
  (fun st => P st /\\ beval st b=true)
规则：{{P}} assume b {{fun st => P st /\\ beval st b=true}}

Soundness case：
intros st st' HE HP. inversion HE; subst.
split; [exact HP | assumption].

Completeness case：已知 Valid {{P}} assume b {{Q}}。
先证 (fun st => P st /\\ beval st b=true) ->> Q：
  intros st [HP Hb]. apply (Hvalid st st).
  - apply E_Assume. exact Hb.
  - exact HP.
再：eapply H_Consequence_post.
  - apply H_Assume.
  - exact implication.

编码：assume b ≃ if b then skip else while true do skip end
（仅在 partial correctness / terminating behavior 意义下）。"""),
]

S += [NextPageTemplate("back"), PageBreak(),
    H1("6  Small-step 与类型安全总图"),
    C("""normal_form R t := ~ exists t', R t t'
stuck t := normal_form step t /\\ ~ value t
progress:      empty|-t:T -> value t \\/ exists t', t-->t'
preservation:  empty|-t:T -> t-->t' -> empty|-t':T
soundness:     empty|-t:T -> t-->*t' -> ~stuck t'
uniqueness:    G|-t:T -> G|-t:T' -> T=T'"""),
    table([
        ["规则改动", "Progress", "Preservation", "类型唯一", "step 确定性"],
        ["删 evaluation", "可能坏", "保持", "不变", "保持"],
        ["加 evaluation", "保持", "可能坏", "不变", "可能坏"],
        ["删 typing", "保持", "可能坏", "保持", "不变"],
        ["加 typing", "可能坏", "可能坏", "可能坏", "不变"],
    ], [22 * mm, 17 * mm, 20 * mm, 18 * mm, COL_W - 77 * mm], font=4.7),
    P("判断时只看量化对象：Progress 量化 typed term；Preservation 量化 step；Uniqueness 只看 typing relation；Determinism 只看 step relation。"),
    H1("7  STLC：定义、Typing Rules、经典证明"),
    C("""T ::= Bool | T -> T
t ::= x | \\x:T,t | t t | true | false | if t then t else t
v ::= \\x:T,t | true | false

[x:=s]x=s; [x:=s]y=y (x<>y)
[x:=s](\\x:T,t)=\\x:T,t
[x:=s](\\y:T,t)=\\y:T,[x:=s]t (x<>y)
[x:=s](t1 t2)=([x:=s]t1) ([x:=s]t2)

value v -> (\\x:T,t) v --> [x:=v]t       ST_AppAbs
t1-->t1' -> t1 t2 --> t1' t2              ST_App1
value v1 -> t2-->t2' -> v1 t2 --> v1 t2'  ST_App2"""),
    C("""Gamma x = T
------------- T_Var
Gamma |- x:T

x:T1;Gamma |- t2:T2
--------------------- T_Abs
Gamma |- \\x:T1,t2 : T1->T2

Gamma|-t1:T1->T2   Gamma|-t2:T1
-------------------------------- T_App
Gamma|-t1 t2:T2

Gamma|-t1:Bool Gamma|-t2:T Gamma|-t3:T
--------------------------------------- T_If
Gamma|-if t1 then t2 else t3:T"""),
    H2("Canonical forms：Progress 的桥"),
    C("""canonical_forms_bool:
  empty|-t:Bool -> value t -> t=true \\/ t=false
canonical_forms_fun:
  empty|-t:T1->T2 -> value t -> exists x u, t=\\x:T1,u

Proof pattern:
  intros t HT HV. inversion HV; subst; inversion HT; eauto.
(* value 按语法分类；typing inversion 排除类型不匹配的值。 *)"""),
    H2("Progress：application / if 代表分支"),
    C("""induction HT; eauto.
- (* T_App *)
  destruct IHHT1 as [V1|[t1' S1]].
  + destruct IHHT2 as [V2|[t2' S2]].
    * destruct (canonical_forms_fun _ _ _ HT1 V1) as [x [u ->]].
      right; eexists; apply ST_AppAbs; exact V2.
    * right; eexists; apply ST_App2; eauto.
  + right; eexists; apply ST_App1; eauto.
- (* T_If *)
  destruct IHHT1 as [Vg|[g' Sg]].
  + destruct (canonical_forms_bool _ HT1 Vg); subst; eauto.
  + right; eexists; apply ST_If; eauto."""),
    H2("Type soundness：对 multi 归纳"),
    C("""Corollary soundness : empty|-t:T -> t-->*t' -> ~stuck t'.
Proof.
  intros t t' T HT Hmulti. induction Hmulti.
  - intros [Hnf Hnv]. destruct (progress _ _ HT) as [Hv|[u Hu]].
    + contradiction.
    + apply Hnf. exists u. exact Hu.
  - apply IHHmulti. eapply preservation; eauto.
Qed.
(* 每走一步用 preservation 更新 typing，终点用 progress 排除 stuck。 *)"""),
    H1("8  Weakening / Substitution / Preservation"),
    P(f"这三步不是独立背诵：β-reduction 产生 substitution；证明 substitution 的变量分支需要把闭项 v 放进任意上下文，因此先证明 weakening。依赖链：{B('weakening → substitution → preservation')}。"),
    C("""weakening:
  includedin Gamma Gamma' -> Gamma|-t:T -> Gamma'|-t:T
weakening_empty:
  empty|-v:U -> Gamma|-v:U

substitution_preserves_typing:
  x|->U;Gamma |- t:T -> empty|-v:U -> Gamma|-[x:=v]t:T"""),
    H2("Weakening 模板"),
    C("""intros Gamma Gamma' t T Hinc HT.
generalize dependent Gamma'. induction HT; intros; eauto.
(* T_Abs *) apply T_Abs. apply IHHT.
apply includedin_update. exact Hinc.
(* 解释：binder 同时扩展两个 context，包含关系仍成立。 *)"""),
    H2("Substitution 的两个难分支"),
    C("""induction t; intros T Gamma HT; inversion HT; subst; simpl; eauto.
- (* variable y *) destruct (eqb_spec x y); subst.
  + rewrite update_eq in Hlookup. injection Hlookup; subst.
    apply weakening_empty. exact Hv.
  + apply T_Var. rewrite update_neq in Hlookup; auto.
- (* abstraction \\y:S,t0 *) destruct (eqb_spec x y); subst; apply T_Abs.
  + rewrite update_shadow in Hbody. exact Hbody.
  + apply IHt. rewrite update_permute; auto.
(* x=y 时 substitution 被 binder 遮蔽；x<>y 时交换两次 update 后套 IH。 *)"""),
    H2("Preservation 的完整结构"),
    C("""intros t t' T HT. generalize dependent t'.
remember empty as Gamma. induction HT; intros t' HS; subst;
  inversion HS; subst; eauto.
- (* T_App + ST_AppAbs *)
  inversion HT1; subst.
  eapply substitution_preserves_typing; eauto.
- (* T_App + ST_App1 *) apply T_App with T1; eauto.
- (* T_App + ST_App2 *) apply T_App with T1; eauto.
(* step inversion 决定子情况；congruence 用 IH；计算规则用 substitution。 *)"""),
    H1("9  MoreSTLC：扩展时如何系统补齐"),
    table([
        ["构造", "value / step", "typing"],
        ["Pair", M("(v1,v2)") + "；先左后右", M("t1:T1,t2:T2 => (t1,t2):T1*T2")],
        ["fst/snd", M("(v1,v2).fst-->v1"), M("t:T1*T2 => t.fst:T1")],
        ["let", M("let x=v in t --> [x:=v]t"), M("t1:T1, x:T1;G|-t2:T2")],
        ["Sum", M("inl/inr") + " 值；case 约简", "两个 case 分支结果同型"],
        ["List", M("nil/cons") + " 值；case", M("List T") + " 且分支同型"],
        ["fix", M("fix (\\x:T,t) --> [x:=fix (\\x:T,t)]t"), M("t:T->T => fix t:T")],
        ["Record", "字段按顺序求值；按标签投影", "字段标签与类型对应"],
    ], [15 * mm, 38 * mm, COL_W - 53 * mm], font=4.55),
    H2("扩展 Progress：每个 eliminator 同一套路"),
    C("""(* 例：fst t *)
destruct IHHT as [V|[t' S]].
- inversion V; subst; try solve_by_invert.
  right. exists v1. apply ST_FstPair; assumption.
- right. exists (fst t'). apply ST_Fst1. exact S.

(* 例：fix t *)
destruct IHHT as [V|[t' S]].
- inversion V; subst; try solve_by_invert.
  right. eexists. apply ST_FixAbs.
- right. eexists. apply ST_Fix1. exact S.
(* 先问被消去项是 value 还是能 step；value 再用 canonical form。 *)"""),
    H2("扩展 Preservation：计算规则模板"),
    C("""inversion Hstep; subst; eauto.
- (* fst pair *) inversion Htyping; subst; assumption.
- (* let value *) eapply substitution_preserves_typing; eauto.
- (* fix abs *) inversion Htyping; subst.
  eapply substitution_preserves_typing; eauto.
(* congruence rule 交给 IH；真正计算的规则用 typing inversion / substitution。 *)"""),
    H1("10  Subtyping：规则、反演、Preservation"),
    C("""S <: S;  S <: Top;  S<:U -> U<:T -> S<:T
S1<:T1, S2<:T2 -> S1*S2 <: T1*T2
T1 <: S1, S2 <: T2 -> S1->S2 <: T1->T2
Gamma|-t:S, S<:T -> Gamma|-t:T                 T_Sub

箭头参数逆变、结果协变：能接收更广参数且返回更具体结果的函数更具体。
Record width：字段更多更具体；depth：字段类型可变为子类型；permutation：标签顺序无关。"""),
    H2("为什么普通 typing inversion 失效"),
    P(f"最后一步可能是 {M('T_Sub')}，所以从“应用有箭头类型”不能直接知道最后规则是 {M('T_App')}。先证明{B('形状反演引理')}：把任意数量的 subsumption 剥掉，得到原始 typing 结构和一个子类型约束。"),
    C("""typing_inversion_abs:
 Gamma|-\\x:S1,t2:T ->
 exists S2, (S1->S2)<:T /\\ (x:S1;Gamma|-t2:S2)

canonical_forms_arrow:
 empty|-v:T1->T2 -> value v -> exists x S t, v=\\x:S,t

sub_inversion_arrow:
 S1->S2 <: T1->T2 -> T1<:S1 /\\ S2<:T2
(* 通常对 subtype derivation 归纳；Trans 分支组合 IH。 *)"""),
    H2("Subtyping Preservation 的 β 分支"),
    C("""(* 已知 (\\x:S,t) v --> [x:=v]t，整体类型 T *)
1. typing inversion application 得函数某箭头 U1->U2、参数 v:U1、U2<:T。
2. inversion abstraction 得 body 在 x:S 下类型 S2，且 S->S2 <: U1->U2。
3. arrow inversion 得 U1 <: S 与 S2 <: U2。
4. 由 v:U1 + T_Sub 得 v:S。
5. substitution 得 [x:=v]t:S2；两次 subsumption 到 T。
(* 真正难点是 subtype transitivity / narrowing / inversion 的配合。 *)"""),
    H1("11  Typechecker / Uniqueness"),
    C("""type_check G x = G x
type_check G (\\x:T1,t2) =
  match type_check (x|->T1;G) t2 with Some T2 => Some(T1->T2) | None=>None end
type_check G (t1 t2) =
  match type_check G t1, type_check G t2 with
  | Some(T11->T12), Some T2 => if eqb_ty T11 T2 then Some T12 else None
  | _,_ => None end

Sound:    type_check G t=Some T -> G|-t:T
Complete: G|-t:T -> type_check G t=Some T"""),
    H2("Sound / Complete 模板差异"),
    C("""(* Sound：对 term 归纳，拆计算结果 *)
induction t; simpl; intros T H; repeat break_match; try discriminate;
  injection H; intros; subst; eauto using eqb_ty__eq.

(* Complete：对 typing derivation 归纳 *)
induction HT; simpl; rewrite ?IHHT, ?IHHT1, ?IHHT2, ?eqb_ty_refl; reflexivity.

(* Unique types：对第一棵 typing 推导归纳，第二棵 inversion *)
induction HT1; intros T' HT2; inversion HT2; subst; eauto.
(* App 分支先用 IH 证明两个箭头类型相等，再 injection 得结果类型相等。 *)"""),
    P(f"加入 unrestricted {M('T_Sub')} 后同一项可有多个超类型，普通 uniqueness 不再成立；替代目标通常是 principal/minimal type，或“两个类型有共同关系”。"),
    H1("12  Equivalence / Optimization / Normalization"),
    C("""aequiv a1 a2 := forall st, aeval st a1 = aeval st a2
bequiv b1 b2 := forall st, beval st b1 = beval st b2
cequiv c1 c2 := forall st st', (st=[c1]=>st' <-> st=[c2]=>st')
atrans_sound f := forall a, aequiv a (f a)  (* b/c 类似 *)"""),
    H2("结构递归优化器正确性模板"),
    C("""Theorem fold_constants_aexp_sound : forall a,
  aequiv a (fold_constants_aexp a).
Proof.
  intros a st. induction a; simpl; try rewrite IHa1, IHa2;
  repeat break_match; simpl; reflexivity.
Qed.

Theorem fold_constants_com_sound : forall c, cequiv c (fold_constants_com c).
Proof.
  induction c; simpl; try apply congruence_theorem; auto.
  (* 条件化为常量时，用 if_true/if_false；while 用 loop_unrolling/while_false。 *)
Qed."""),
    H2("Normalization 的证明层次"),
    P(f"{B('normalizing')} 只要求存在到正规形的有限路径；{B('strongly normalizing')} 排除所有无限路径。STLC 的强规范化通常不能只靠结构归纳，因为 β 替换会复制项；使用 logical relation/reducibility：按类型定义 reducible，证明闭合性与 fundamental lemma，再推出良类型闭项规范化。加入 general recursion {M('fix')} 或 references 后可发散，但 Progress/Preservation 仍可成立。"),
    H1("13  References / Store：为何 Preservation 要变形"),
    CC("""T ::= ... | Unit | Ref T
t ::= ... | unit | ref t | !t | t:=t | loc l
v ::= ... | unit | loc l
store := list tm; store_ty := list ty

ref v / st --> loc |st| / (st++[v])
!(loc l) / st --> lookup l st / st          (l<|st|)
loc l := v / st --> unit / replace l v st   (l<|st|)

G/ST|-t:T => G/ST|-ref t:Ref T
G/ST|-t:Ref T => G/ST|-!t:T
G/ST|-t1:Ref T, G/ST|-t2:T => G/ST|-t1:=t2:Unit
l<|ST| => G/ST|-loc l : Ref(ST[l])"""),
    CC("""store_well_typed ST st :=
  length ST=length st /\\
  forall l<length st, empty/ST |- lookup l st : ST[l]

preservation:
 empty/ST|-t:T -> store_well_typed ST st -> t/st-->t'/st' ->
 exists ST', extends ST' ST /\\ empty/ST'|-t':T /\\ store_well_typed ST' st'."""),
    H2("Heap 构造题模板"),
    CC("""(* 第 k 次 ref 得 loc k；allocation 在 store 尾部追加。 *)
目标 [v0;v1]: let r0=ref v0 in let r1=ref v1 in (r0,r1)
              -->* (loc 0,loc 1) / [v0;v1]
alias: let r=ref v in (r,r) -->* (loc 0,loc 0) / [v]

(* closure 互引：先占位，再 assignment 回填 *)
let r0=ref dummy in let r1=ref dummy in
 r0:=(\\x:Unit,(!r1) x); r1:=(\\x:Unit,(!r0) x); (r0,r1)
--> * (loc 0,loc 1) /
 [(\\x:Unit,!(loc 1) x); (\\x:Unit,!(loc 0) x)]

(* 两 closure 都引用 loc 1 *)
let r0=ref dummy in let r1=ref dummy in
 r0:=(\\x:Unit,!r1); r1:=(\\x:Unit,!r1); (r0,r1)

(* record：末节点 inr 为 acyclic；改成指回 r0 即 cyclic *)
let r0=ref dummy in let r1=ref dummy in
 r0:={value=1,next=inl Unit r1};
 r1:={value=2,next=inr T unit};       (* acyclic *)
 r1:={value=2,next=inl Unit r0}.      (* cyclic variant *)

检查：数 ref 定 loc；CBV substitution；assignment 只 replace、不增长 store。"""),
    H2("三个关键 store 引理及作用"),
    bullets([
        f"{M('assign_pres_store_typing')}：用同型值替换已有 cell，长度不变；按 {M('l=l\'')} 与否使用 {M('lookup_replace_eq/neq')}。",
        f"{M('store_weakening')}：{M('ST\' extends ST')} 时旧项仍可定型；location 分支靠 {M('extends_lookup')}。",
        f"{M('store_well_typed_app')}：若 st/ST 良型且 v:T，则 {M('st++[v]')} 对 {M('ST++[T]')} 良型；旧位置用 weakening，新末尾位置直接用 v:T。",
    ]),
    H2("Preservation 的 Ref / Deref / Assign 分支"),
    CC("""ST_RefValue:
  choose ST' = ST ++ [T1];
  T_Loc 给 loc |st| : Ref T1；store_well_typed_app 保证新 store。

ST_DerefLoc:
  ST'=ST；由 store_well_typed 取出 lookup l st : ST[l]；
  inversion T_Loc 把目标 T 与 ST[l] 对齐。

ST_Assign:
  ST'=ST；结果 unit:Unit；
  inversion T_Loc 得右值类型是 ST[l]，套 assign_pres_store_typing。

congruence steps:
  对子项用 IH 得某扩展 ST'，再用 store_weakening 给其余子项改用 ST'。"""),
]


def flatten(xs):
    for x in xs:
        if isinstance(x, list):
            yield from flatten(x)
        else:
            yield x


doc.build(list(flatten(S)))
print(OUT)
