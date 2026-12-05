"""Shared helpers for building the question bank."""
from fractions import Fraction as F

MINUS = "−"


def num(v):
    """Format an int / Fraction / float for display."""
    if isinstance(v, F):
        if v.denominator == 1:
            v = v.numerator
        else:
            sign = MINUS if v < 0 else ""
            return f"{sign}{abs(v.numerator)}/{v.denominator}"
    if isinstance(v, float):
        if v.is_integer():
            v = int(v)
        else:
            v = round(v, 4)
    return str(v).replace("-", MINUS)


def ans(v):
    """Canonical answer string for student-produced responses (ASCII)."""
    return num(v).replace(MINUS, "-")


def var(v="x"):
    return f"<i>{v}</i>"


def poly(cs, v="x"):
    """Polynomial from coefficients (highest degree first) as HTML."""
    n = len(cs) - 1
    parts = []
    for i, c in enumerate(cs):
        p = n - i
        if c == 0:
            continue
        sign = MINUS if c < 0 else "+"
        a = abs(c)
        if p == 0:
            body = num(a)
        else:
            coef = "" if a == 1 else num(a)
            body = coef + var(v) + (f"<sup>{p}</sup>" if p > 1 else "")
        parts.append((sign, body))
    if not parts:
        return "0"
    s = (MINUS if parts[0][0] == MINUS else "") + parts[0][1]
    for sign, body in parts[1:]:
        s += f" {sign} {body}"
    return s


def coef(c, body):
    """Coefficient times a term, SAT style: 1x → x, −1x → −x, 3/5 → (3/5)x."""
    c = F(c)
    sign = MINUS if c < 0 else ""
    a = abs(c)
    if a == 1:
        return sign + body
    if a.denominator != 1:
        return f"{sign}({num(a)}){body}"
    return sign + num(a) + body


def plus(c, body=""):
    """' + 3x' or ' − 3x' for appending a term (body may be empty for a constant)."""
    if c == 0:
        return ""
    return f" {'+' if c > 0 else MINUS} {coef(abs(c), body) if body else num(abs(c))}"


def signed(c):
    """' + 5' or ' − 5' for appending a constant."""
    if c == 0:
        return ""
    return f" {'+' if c > 0 else MINUS} {num(abs(c))}"


def mc(rng, correct, distractors, fmt=num, filler=None):
    """Build four unique, shuffled choices. Returns (choices, answer_index)."""
    c = fmt(correct)
    out = [c]
    for d in distractors:
        s = fmt(d)
        if s not in out:
            out.append(s)
        if len(out) == 4:
            break
    k = 1
    while len(out) < 4:
        if filler is None:
            cand = fmt(correct + k) if (k % 2) else fmt(correct - k)
        else:
            cand = fmt(filler(k))
        if cand not in out:
            out.append(cand)
        k += 1
    rng.shuffle(out)
    return out, out.index(c)


def Q(section, domain, skill, difficulty, prompt, explanation, *, choices=None,
      answer=None, passage=None):
    q = {
        "section": section,
        "domain": domain,
        "skill": skill,
        "difficulty": difficulty,
        "prompt": prompt,
        "explanation": explanation,
    }
    if passage:
        q["passage"] = passage
    if choices is not None:
        q["type"] = "mc"
        q["choices"] = choices
        q["answer"] = answer
    else:
        q["type"] = "spr"
        q["answer"] = answer
    return q


RW_DOMAINS = {
    "Words in Context": "Craft and Structure",
    "Text Structure and Purpose": "Craft and Structure",
    "Cross-Text Connections": "Craft and Structure",
    "Central Ideas and Details": "Information and Ideas",
    "Command of Evidence": "Information and Ideas",
    "Inferences": "Information and Ideas",
    "Boundaries": "Standard English Conventions",
    "Form, Structure, and Sense": "Standard English Conventions",
    "Transitions": "Expression of Ideas",
    "Rhetorical Synthesis": "Expression of Ideas",
}

CONV_PROMPT = "Which choice completes the text so that it conforms to the conventions of Standard English?"
WIC_PROMPT = "Which choice completes the text with the most logical and precise word or phrase?"
TR_PROMPT = "Which choice completes the text with the most logical transition?"


def R(skill, passage, prompt, choices, answer, explanation, diff=2):
    """Reading & Writing item. `answer` is the index of the correct choice as written."""
    assert len(choices) == 4 and len(set(choices)) == 4, choices
    return Q("rw", RW_DOMAINS[skill], skill, diff, prompt, explanation,
             choices=list(choices), answer=answer, passage=passage)


def conv(skill, passage, choices, answer, explanation, diff=2):
    return R(skill, passage, CONV_PROMPT, choices, answer, explanation, diff)


def wic(passage, choices, answer, explanation, diff=2):
    return R("Words in Context", passage, WIC_PROMPT, choices, answer, explanation, diff)


def tr(passage, choices, answer, explanation, diff=2):
    return R("Transitions", passage, TR_PROMPT, choices, answer, explanation, diff)
