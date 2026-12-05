"""Parameterized SAT-style math question templates.

Each template takes a random.Random and returns one question dict.
TEMPLATES maps template function -> number of questions to produce.
"""
import math
from fractions import Fraction as F

from qlib import MINUS, Q, ans, coef, mc, num, plus, poly, signed, var

ALG = "Algebra"
ADV = "Advanced Math"
PSD = "Problem-Solving and Data Analysis"
GEO = "Geometry and Trigonometry"
x = var("x")
y = var("y")


def M(domain, skill, diff, prompt, expl, **kw):
    return Q("math", domain, skill, diff, prompt, expl, **kw)


def nz(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v != 0:
            return v


def dec(v):
    """Show a fraction as a decimal when it terminates (49/2 → 24.5)."""
    v = F(v)
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    return num(float(v)) if d == 1 else num(v)


def par(v):
    return f"({num(v)})" if v < 0 else num(v)


def pi_frac(v):
    """k as a multiple of pi, SAT style: 3π/4, 2π, π, 55π/6."""
    v = F(v)
    n = "" if abs(v.numerator) == 1 else str(abs(v.numerator))
    s = (MINUS if v < 0 else "") + n + "π"
    return s if v.denominator == 1 else f"{s}/{v.denominator}"


# ----------------------------------------------------------------- Algebra

def linear_solve(rng):
    sol = nz(rng, -9, 9)
    a = rng.randint(3, 9)
    c = rng.choice([k for k in range(1, 9) if k != a])
    b = nz(rng, -15, 15)
    d = (a - c) * sol + b
    prompt = f"{poly([a, b])} = {poly([c, d])}<br><br>What value of {x} is the solution to the given equation?"
    expl = (f"Subtract {poly([c, 0])} from both sides: {poly([a - c, b])} = {num(d)}. "
            f"Then {coef(a - c, x)} = {num(d - b)}, so {x} = {num(sol)}.")
    ch, i = mc(rng, sol, [-sol, F(d - b, a + c), sol + 2, F(d + b, a - c)])
    return M(ALG, "Linear equations in one variable", 1, prompt, expl, choices=ch, answer=i)


def linear_distribute(rng):
    sol = rng.randint(-6, 12)
    a = rng.randint(2, 6)
    c = rng.choice([k for k in range(1, 8) if k != a])
    b = rng.randint(1, 9)
    d = a * (sol - b) - c * sol
    k = rng.randint(2, 5)
    m = rng.randint(-6, 6)
    target = k * sol + m
    prompt = (f"{num(a)}({x} {MINUS} {b}) = {poly([c, d])}<br><br>"
              f"If {x} satisfies the equation above, what is the value of {poly([k, m])}?")
    expl = (f"Distribute: {poly([a, -a * b])} = {poly([c, d])}. Collect terms: "
            f"{coef(a - c, x)} = {num(d + a * b)}, so {x} = {num(sol)}. "
            f"Then {poly([k, m])} = {num(k)}({num(sol)}){signed(m)} = {num(target)}.")
    return M(ALG, "Linear equations in one variable", 2, prompt, expl, answer=ans(target))


def slope_two_points(rng):
    while True:
        x1, x2 = rng.sample(range(-8, 9), 2)
        y1, y2 = rng.randint(-9, 9), rng.randint(-9, 9)
        if y1 != y2:
            break
    m = F(y2 - y1, x2 - x1)
    prompt = f"A line in the {x}{y}-plane passes through the points ({num(x1)}, {num(y1)}) and ({num(x2)}, {num(y2)}). What is the slope of the line?"
    expl = f"Slope = (change in {y}) / (change in {x}) = ({num(y2)} {MINUS} {par(y1)}) / ({num(x2)} {MINUS} {par(x1)}) = {num(y2 - y1)}/{num(x2 - x1)} = {num(m)}."
    ch, i = mc(rng, m, [1 / m, -m, -1 / m, m + 1])
    return M(ALG, "Linear equations in two variables", 1, prompt, expl, choices=ch, answer=i)


def y_intercept(rng):
    m = F(nz(rng, -5, 5), rng.choice([1, 1, 2, 3]))
    p = rng.randint(-6, 6)
    q = rng.randint(-10, 10)
    b = q - m * p
    if b.denominator != 1 and rng.random() < 0.5:
        return y_intercept(rng)
    prompt = (f"A line in the {x}{y}-plane has a slope of {num(m)} and passes through the point ({num(p)}, {num(q)}). "
              f"What is the {y}-coordinate of the line's {y}-intercept?")
    expl = (f"Use {y} = {var('m')}{x} + {var('b')}: {num(q)} = ({num(m)})({num(p)}) + {var('b')}, so "
            f"{var('b')} = {num(q)} {MINUS} {par(m * p)} = {num(b)}.")
    return M(ALG, "Linear equations in two variables", 2, prompt, expl, answer=ans(b))


def perpendicular(rng):
    A = rng.randint(1, 7)
    B = nz(rng, -7, 7)
    C = nz(rng, -12, 12)
    if math.gcd(A, abs(B)) != 1 or abs(B) == 1:
        return perpendicular(rng)
    m = F(-A, B)
    kind = rng.choice(["perpendicular", "parallel"])
    target = -1 / m if kind == "perpendicular" else m
    prompt = (f"Line {var('k')} is defined by {poly([A, 0])}{' + ' if B > 0 else f' {MINUS} '}{'' if abs(B) == 1 else abs(B)}{y} = {num(C)}. "
              f"Line {var('j')} is {kind} to line {var('k')} in the {x}{y}-plane. What is the slope of line {var('j')}?")
    expl = (f"Solve for {y}: {y} = {coef(m, x)}{signed(F(C, B))}, so line {var('k')} has slope {num(m)}. "
            + ("Perpendicular slopes are negative reciprocals, so the slope of line "
               f"{var('j')} is {num(target)}." if kind == "perpendicular"
               else f"Parallel lines have equal slopes, so the slope of line {var('j')} is {num(target)}."))
    ch, i = mc(rng, target, [-target, 1 / target, -1 / target, F(A, B) if F(A, B) != target else F(B, A)])
    return M(ALG, "Linear equations in two variables", 2, prompt, expl, choices=ch, answer=i)


def system_solve(rng):
    xs, ys = rng.randint(-6, 8), rng.randint(-6, 8)
    while True:
        a1, b1, a2, b2 = (nz(rng, -5, 6) for _ in range(4))
        if a1 * b2 - a2 * b1 != 0:
            break
    c1, c2 = a1 * xs + b1 * ys, a2 * xs + b2 * ys

    def eq(a, b, c):
        s = poly([a, 0])
        s += f" {'+' if b > 0 else MINUS} {'' if abs(b) == 1 else abs(b)}{y}"
        return f"{s} = {num(c)}"

    ask = rng.choice(["x", "y", "x+y"])
    target = {"x": xs, "y": ys, "x+y": xs + ys}[ask]
    label = {"x": x, "y": y, "x+y": f"{x} + {y}"}[ask]
    prompt = (f"{eq(a1, b1, c1)}<br>{eq(a2, b2, c2)}<br><br>The solution to the given system of equations is ({x}, {y}). "
              f"What is the value of {label}?")
    expl = (f"Use elimination or substitution (or graph both lines in a calculator). The lines intersect at "
            f"({num(xs)}, {num(ys)}), so {label} = {num(target)}.")
    return M(ALG, "Systems of two linear equations", 2, prompt, expl, answer=ans(target))


def system_special(rng):
    a, b = rng.randint(2, 7), rng.randint(2, 9)
    if math.gcd(a, b) != 1:
        return system_special(rng)
    m = rng.randint(2, 4)
    c = rng.randint(3, 15)
    if rng.random() < 0.5:
        e = c * m + rng.choice([-3, -1, 1, 2, 5])
        prompt = (f"{num(a)}{x} + {num(b)}{y} = {num(c)}<br>{var('k')}{x} + {num(b * m)}{y} = {num(e)}<br><br>"
                  f"In the given system of equations, {var('k')} is a constant. If the system has no solution, what is the value of {var('k')}?")
        expl = (f"A system of two linear equations has no solution when the lines are parallel but distinct. "
                f"The {y}-coefficient was multiplied by {m}, so the {x}-coefficient must be too: {var('k')} = {m}({a}) = {a * m}. "
                f"Because {num(e)} ≠ {m}({c}) = {c * m}, the lines are distinct.")
        return M(ALG, "Systems of two linear equations", 3, prompt, expl, answer=ans(a * m))
    prompt = (f"{num(a)}{x} + {num(b)}{y} = {num(c)}<br>{num(a * m)}{x} + {num(b * m)}{y} = {var('r')}<br><br>"
              f"In the given system of equations, {var('r')} is a constant. If the system has infinitely many solutions, what is the value of {var('r')}?")
    expl = (f"Infinitely many solutions means the two equations describe the same line. The second equation's coefficients are "
            f"{m} times the first, so {var('r')} = {m}({c}) = {c * m}.")
    return M(ALG, "Systems of two linear equations", 3, prompt, expl, answer=ans(c * m))


CARRY = [
    ("An elevator has a maximum capacity of {W} pounds. A worker who weighs {D} pounds will ride the elevator with boxes that each weigh {B} pounds.",
     "What is the maximum number of boxes the worker can bring on the elevator in one trip?"),
    ("A delivery truck can carry at most {W} kilograms. The truck already holds equipment weighing {D} kilograms, and each crate weighs {B} kilograms.",
     "What is the greatest number of crates that can be loaded onto the truck?"),
    ("A gift card has a balance of ${W}. Maya spends ${D} on a book and then buys notebooks that cost ${B} each.",
     "What is the greatest number of notebooks she can buy with the remaining balance?"),
]


def inequality_word(rng):
    tmpl, ask = rng.choice(CARRY)
    B = rng.randint(12, 45)
    D = rng.randint(60, 220) if "$" not in tmpl else rng.randint(8, 25)
    if "$" in tmpl:
        B = rng.randint(3, 9)
        W = rng.choice([50, 75, 100, 120])
    else:
        W = rng.choice([1500, 1800, 2000, 2400, 2500, 3000])
    n = (W - D) // B
    prompt = tmpl.format(W=W, D=D, B=B) + " " + ask
    expl = (f"Let {var('n')} be the number of items. Then {D} + {B}{var('n')} ≤ {W}, so {var('n')} ≤ {W - D}/{B} ≈ "
            f"{(W - D) / B:.2f}. The number of items must be a whole number, so the maximum is {n}.")
    return M(ALG, "Linear inequalities", 2, prompt, expl, answer=ans(n))


MODELS = [
    ("A plumber charges for a repair using the equation {Y} = {b} + {m}{h}, where {Y} is the total charge, in dollars, for {h} hours of work.",
     "C", "h", (45, 95), (60, 120),
     "the amount the plumber charges for each hour of work",
     "a fixed fee the plumber charges regardless of the number of hours worked",
     ["the total charge for {h} hours of work", "the number of hours the repair takes"]),
    ("The height of a burning candle can be modeled by {Y} = {b} {MINUS} {m}{h}, where {Y} is the height, in centimeters, of the candle {h} hours after it was lit.",
     "H", "t", (18, 32), (2, 4),
     "the number of centimeters by which the candle's height decreases each hour",
     "the height, in centimeters, of the candle when it was lit",
     ["the number of hours it takes the candle to burn completely", "the height of the candle after one hour"]),
    ("Dev's savings account balance is modeled by {Y} = {b} + {m}{h}, where {Y} is the balance, in dollars, {h} weeks after he started saving.",
     "S", "w", (150, 400), (15, 60),
     "the amount, in dollars, Dev adds to the account each week",
     "the balance, in dollars, when Dev started saving",
     ["the number of weeks Dev has been saving", "the total balance after one year"]),
    ("Water drains from a tank so that {Y} = {b} {MINUS} {m}{h}, where {Y} is the volume of water, in liters, remaining in the tank {h} minutes after draining began.",
     "V", "m", (800, 1500), (12, 40),
     "the number of liters of water that drain from the tank each minute",
     "the volume of water, in liters, in the tank when draining began",
     ["the number of minutes needed to empty the tank", "the volume of water that remains after one hour"]),
    ("A botanist models the height of a young tree as {Y} = {b} + {m}{h}, where {Y} is the height, in feet, of the tree {h} years after it was planted.",
     "T", "y", (3, 8), (2, 3),
     "the number of feet the tree grows each year",
     "the height, in feet, of the tree when it was planted",
     ["the number of years since the tree was planted", "the maximum height the tree will reach"]),
    ("A streaming service's subscriber count is modeled by {Y} = {b} + {m}{h}, where {Y} is the number of subscribers, in thousands, {h} months after launch.",
     "N", "d", (20, 90), (4, 15),
     "the increase, in thousands, in the number of subscribers each month",
     "the number of subscribers, in thousands, at launch",
     ["the number of months since launch", "the total number of subscribers after one month"]),
]


def interpret_linear(rng):
    tmpl, Y, h, br, mr, slope_m, int_m, others = rng.choice(MODELS)
    b, m = rng.randint(*br), rng.randint(*mr)
    if b == m:
        return interpret_linear(rng)
    text = tmpl.format(Y=var(Y), h=var(h), b=b, m=m, MINUS=MINUS)
    which = rng.choice(["slope", "intercept"])
    val = m if which == "slope" else b
    correct = slope_m if which == "slope" else int_m
    wrong = [int_m if which == "slope" else slope_m] + [o.format(h=var(h)) for o in others]
    ch, i = mc(rng, correct, wrong, fmt=lambda s: s[0].upper() + s[1:])
    prompt = f"{text} What is the best interpretation of {val} in this context?"
    expl = (f"In a linear model, the constant term is the starting value and the coefficient of {var(h)} is the rate of change per unit of {var(h)}. "
            f"Here {val} is the {'rate of change' if which == 'slope' else 'starting value'}: {correct}.")
    return M(ALG, "Linear functions", 1, prompt, expl, choices=ch, answer=i)


def linear_from_values(rng):
    m = nz(rng, -6, 7)
    b = rng.randint(-10, 15)
    p, q = rng.sample(range(-3, 8), 2)
    k = rng.randint(8, 15)
    f = lambda t: m * t + b
    prompt = (f"For the linear function {var('f')}, {var('f')}({num(p)}) = {num(f(p))} and {var('f')}({num(q)}) = {num(f(q))}. "
              f"What is the value of {var('f')}({k})?")
    expl = (f"Slope = ({num(f(q))} {MINUS} {par(f(p))}) / ({num(q)} {MINUS} {par(p)}) = {num(m)}. "
            f"Then {var('f')}({x}) = {poly([m, b])}, so {var('f')}({k}) = {coef(m, f'({k})')}{signed(b)} = {num(f(k))}.")
    return M(ALG, "Linear functions", 2, prompt, expl, answer=ans(f(k)))


TICKETS = [
    ("A school play sold adult tickets for ${a} each and student tickets for ${c} each. The play earned ${R} from selling {x} adult tickets and {y} student tickets.", ),
    ("A bakery sells muffins for ${a} each and cookies for ${c} each. One morning, the bakery earned ${R} by selling {x} muffins and {y} cookies.", ),
    ("A gym charges ${a} for a day pass and ${c} for a class pass. Last week it collected ${R} from {x} day passes and {y} class passes.", ),
    ("At a fundraiser, large candles sold for ${a} each and small candles sold for ${c} each. The fundraiser raised ${R} by selling {x} large and {y} small candles.", ),
]


def build_equation(rng):
    (tmpl,) = rng.choice(TICKETS)
    a, c = rng.sample(range(3, 16), 2)
    nx, ny = rng.randint(20, 90), rng.randint(20, 90)
    R = a * nx + c * ny
    prompt = tmpl.format(a=a, c=c, R=R, x=x, y=y) + " Which equation represents this situation?"
    correct = f"{a}{x} + {c}{y} = {R}"
    wrong = [f"{c}{x} + {a}{y} = {R}", f"{a + c}({x} + {y}) = {R}", f"{a}{x} {MINUS} {c}{y} = {R}",
             f"{x} + {y} = {R}"]
    ch, i = mc(rng, correct, wrong, fmt=str)
    expl = f"Revenue from the first item is {a}{x} and from the second is {c}{y}. Together they equal {R}: {correct}."
    return M(ALG, "Linear equations in two variables", 1, prompt, expl, choices=ch, answer=i)


def infinite_solutions(rng):
    mult = rng.randint(2, 6)
    p = nz(rng, -5, 6)
    q = nz(rng, -9, 9)
    A, B = mult * p, mult * q
    prompt = (f"{mult}({var('p')}{x}{signed(q)}) = {poly([A, B])}<br><br>In the given equation, {var('p')} is a constant. "
              f"If the equation has infinitely many solutions, what is the value of {var('p')}?")
    expl = (f"The equation has infinitely many solutions when both sides are identical. The left side is "
            f"{mult}{var('p')}{x}{signed(mult * q)}, so {mult}{var('p')} = {num(A)} and {var('p')} = {num(p)}.")
    return M(ALG, "Linear equations in one variable", 2, prompt, expl, answer=ans(p))


def abs_value(rng):
    a = nz(rng, -9, 12)
    b = rng.randint(2, 12)
    k = rng.choice([1, 2])
    if k == 1:
        prompt = f"|{x}{signed(-a)}| = {b}<br><br>What is the sum of the solutions to the given equation?"
        expl = f"{x}{signed(-a)} = {b} or {x}{signed(-a)} = {MINUS}{b}, so {x} = {num(a + b)} or {x} = {num(a - b)}. The sum is {num(2 * a)}."
        return M(ALG, "Linear equations in one variable", 2, prompt, expl, answer=ans(2 * a))
    s1, s2 = F(a + b, 2), F(a - b, 2)
    prompt = f"|2{x}{signed(-a)}| = {b}<br><br>Which of the following is a solution to the given equation?"
    expl = f"2{x}{signed(-a)} = ±{b}, so 2{x} = {num(a + b)} or 2{x} = {num(a - b)}, giving {x} = {num(s1)} or {x} = {num(s2)}."
    ch, i = mc(rng, s1, [F(b - a, 2), F(-a - b, 2), a + b if a + b != s2 else a + b + 1])
    if num(s2) in ch and ch.index(num(s2)) != i:
        return abs_value(rng)
    return M(ALG, "Linear equations in one variable", 2, prompt, expl, choices=ch, answer=i)


# ------------------------------------------------------------ Advanced Math

def quad_positive_root(rng):
    r1 = rng.randint(1, 12)
    r2 = -rng.randint(1, 12)
    a = rng.choice([1, 1, 1, 2, 3])
    b, c = -a * (r1 + r2), a * r1 * r2
    prompt = f"{poly([a, b, c])} = 0<br><br>What is the positive solution to the given equation?"
    expl = (f"{'Divide by ' + str(a) + ' and f' if a > 1 else 'F'}actor: ({x}{signed(-r1)})({x}{signed(-r2)}) = 0. "
            f"The solutions are {x} = {r1} and {x} = {num(r2)}, so the positive solution is {r1}.")
    return M(ADV, "Nonlinear equations and systems", 1, prompt, expl, answer=ans(r1))


def quad_sum_product(rng):
    a = rng.randint(2, 6)
    b, c = nz(rng, -20, 20), nz(rng, -20, 20)
    if b * b - 4 * a * c <= 0:
        return quad_sum_product(rng)
    which = rng.choice(["sum", "product"])
    val = F(-b, a) if which == "sum" else F(c, a)
    prompt = f"{poly([a, b, c])} = 0<br><br>What is the {which} of the solutions to the given equation?"
    expl = (f"For {var('a')}{x}<sup>2</sup> + {var('b')}{x} + {var('c')} = 0, the sum of the solutions is {MINUS}{var('b')}/{var('a')} "
            f"and the product is {var('c')}/{var('a')}. Here the {which} is "
            + (f"{MINUS}({num(b)})/{a} = {num(val)}." if which == "sum" else f"{num(c)}/{a}" + ("." if F(c, a).denominator == a else f" = {num(val)}.")))
    wrong = [F(b, a), F(-c, a), F(c, a) if which == "sum" else F(-b, a), -val + 1]
    ch, i = mc(rng, val, wrong)
    return M(ADV, "Nonlinear equations and systems", 3, prompt, expl, choices=ch, answer=i)


def vertex(rng):
    a = rng.choice([1, 1, 2, 3, -1, -2])
    h, k = nz(rng, -7, 7), rng.randint(-12, 15)
    cs = [a, -2 * a * h, a * h * h + k]
    ext = "minimum" if a > 0 else "maximum"
    ask = rng.choice(["value", "x"])
    if ask == "value":
        prompt = f"{var('f')}({x}) = {poly(cs)}<br><br>What is the {ext} value of the function {var('f')}?"
        expl = (f"Complete the square: {var('f')}({x}) = {'' if a == 1 else ('−' if a == -1 else num(a))}({x}{signed(-h)})<sup>2</sup>{signed(k)}. "
                f"The vertex is ({num(h)}, {num(k)}), so the {ext} value is {num(k)}.")
        return M(ADV, "Nonlinear functions", 2, prompt, expl, answer=ans(k))
    prompt = f"{var('f')}({x}) = {poly(cs)}<br><br>For what value of {x} does {var('f')}({x}) reach its {ext}?"
    expl = f"The vertex of a parabola is at {x} = {MINUS}{var('b')}/(2{var('a')}) = {MINUS}({num(cs[1])})/(2·{par(a)}) = {num(h)}."
    return M(ADV, "Nonlinear functions", 2, prompt, expl, answer=ans(h))


def exponent_rules(rng):
    a, b = rng.randint(2, 9), rng.randint(2, 9)
    c = rng.randint(1, a + b - 1)
    p = rng.choice([1, 2, 3])
    n = p * (a + b) - c
    prompt = (f"({x}<sup>{a}</sup> · {x}<sup>{b}</sup>)<sup>{p}</sup> / {x}<sup>{c}</sup> = {x}<sup>{var('n')}</sup><br><br>"
              f"If the equation is true for all {x} &gt; 1, what is the value of {var('n')}?") if p > 1 else (
        f"({x}<sup>{a}</sup> · {x}<sup>{b}</sup>) / {x}<sup>{c}</sup> = {x}<sup>{var('n')}</sup><br><br>"
        f"If the equation is true for all {x} &gt; 1, what is the value of {var('n')}?")
    expl = (f"Add exponents when multiplying ({a} + {b} = {a + b}), "
            + (f"multiply when raising to a power ({p} · {a + b} = {p * (a + b)}), " if p > 1 else "")
            + f"and subtract when dividing: {p * (a + b)} {MINUS} {c} = {n}.")
    return M(ADV, "Equivalent expressions", 1, prompt, expl, answer=ans(n))


def rational_exponent(rng):
    while True:
        p, q = rng.randint(2, 7), rng.randint(2, 5)
        if p != q and math.gcd(p, q) == 1:
            break

    def root(index, power):
        return f"<sup>{index}</sup>√({x}<sup>{power}</sup>)"

    prompt = f"Which expression is equivalent to {x}<sup>{p}/{q}</sup>, where {x} &gt; 0?"
    correct = root(q, p)
    wrong = [root(p, q), f"({x}<sup>{p}</sup>)/{q}", f"{p}·<sup>{q}</sup>√{x}"]
    ch, i = mc(rng, correct, wrong, fmt=str)
    expl = f"{x}<sup>{var('m')}/{var('n')}</sup> = <sup>{var('n')}</sup>√({x}<sup>{var('m')}</sup>): the denominator is the index of the root and the numerator is the power. So {x}<sup>{p}/{q}</sup> = {correct}."
    return M(ADV, "Equivalent expressions", 2, prompt, expl, choices=ch, answer=i)


GROWTH = [
    ("The population of a town {t} years after 2015 is modeled by {P} = {a}({b})<sup>{t}</sup>.", "population of the town", "year"),
    ("The value, in dollars, of a car {t} years after it was purchased is modeled by {P} = {a}({b})<sup>{t}</sup>.", "value of the car", "year"),
    ("The number of bacteria in a sample {t} hours after an experiment began is modeled by {P} = {a}({b})<sup>{t}</sup>.", "number of bacteria", "hour"),
    ("The amount of a medication, in milligrams, in a patient's bloodstream {t} hours after a dose is modeled by {P} = {a}({b})<sup>{t}</sup>.", "amount of medication", "hour"),
]


def exp_interpret(rng):
    tmpl, what, unit = rng.choice(GROWTH)
    grow = what in ("population of the town", "number of bacteria")
    r = rng.choice([2, 3, 4, 5, 6, 8, 12, 15, 20])
    bval = F(100 + r, 100) if grow else F(100 - r, 100)
    bstr = f"{float(bval):g}"
    a = rng.choice([500, 1200, 8000, 18000, 24000, 300])
    text = tmpl.format(t=var("t"), P=var("P"), a=f"{a:,}", b=bstr)
    verb = "increases" if grow else "decreases"
    other = "decreases" if grow else "increases"
    correct = f"The {what} {verb} by {r}% each {unit}."
    keep = 100 + r if grow else 100 - r
    wrong = [f"The {what} {verb} by {keep}% each {unit}.",
             f"The {what} {other} by {r}% each {unit}.",
             f"The {what} {verb} by {r} each {unit}.",
             f"The {what} {verb} by {float(bval):g}% each {unit}."]
    ch, i = mc(rng, correct, wrong, fmt=str)
    prompt = text + f" Which statement best describes how the {what} changes?"
    expl = (f"In {var('a')}({var('b')})<sup>{var('t')}</sup>, a base of {bstr} = 1 {'+' if grow else MINUS} {r/100:g} means the quantity is multiplied by {bstr} each {unit}, "
            f"so it {verb} by {r}% each {unit}.")
    return M(ADV, "Nonlinear functions", 2, prompt, expl, choices=ch, answer=i)


def exp_build(rng):
    start = rng.choice([200, 500, 800, 1500, 2400, 4000])
    r = rng.choice([3, 4, 5, 6, 10, 15, 25])
    grow = rng.random() < 0.5
    unit = rng.choice(["month", "year", "week"])
    thing = rng.choice(["The number of members of an online club", "The number of fish in a pond",
                        "The number of downloads per day of an app", "The number of visitors to a museum per week"])
    b = f"{(100 + r) / 100 if grow else (100 - r) / 100:g}"
    prompt = (f"{thing} is {start:,} at the start of a study and {'increases' if grow else 'decreases'} by {r}% each {unit}. "
              f"Which equation models the number {var('N')} after {var('t')} {unit}s?")
    correct = f"{var('N')} = {start:,}({b})<sup>{var('t')}</sup>"
    wrong = [f"{var('N')} = {start:,}({r / 100:g})<sup>{var('t')}</sup>",
             f"{var('N')} = {start:,}({(100 - r) / 100 if grow else (100 + r) / 100:g})<sup>{var('t')}</sup>",
             f"{var('N')} = {start:,} {'+' if grow else MINUS} {r / 100:g}{var('t')}"]
    ch, i = mc(rng, correct, wrong, fmt=str)
    expl = (f"A {r}% {'increase' if grow else 'decrease'} multiplies the amount by 1 {'+' if grow else MINUS} {r / 100:g} = {b} each {unit}, "
            f"starting from {start:,}: {correct}.")
    return M(ADV, "Nonlinear functions", 2, prompt, expl, choices=ch, answer=i)


def composition(rng):
    a, b = nz(rng, -4, 5), rng.randint(-9, 9)
    c = rng.randint(1, 9)
    k = rng.randint(-4, 5)
    g = k * k - c
    val = a * g + b
    order = rng.random() < 0.5
    if order:
        prompt = (f"{var('f')}({x}) = {poly([a, b])}<br>{var('g')}({x}) = {poly([1, 0, -c])}<br><br>"
                  f"What is the value of {var('f')}({var('g')}({num(k)}))?")
        expl = f"{var('g')}({num(k)}) = ({num(k)})<sup>2</sup> {MINUS} {c} = {num(g)}. Then {var('f')}({num(g)}) = {coef(a, f'({num(g)})')}{signed(b)} = {num(val)}."
    else:
        inner = a * k + b
        val = inner * inner - c
        prompt = (f"{var('f')}({x}) = {poly([a, b])}<br>{var('g')}({x}) = {poly([1, 0, -c])}<br><br>"
                  f"What is the value of {var('g')}({var('f')}({num(k)}))?")
        expl = f"{var('f')}({num(k)}) = {coef(a, f'({num(k)})')}{signed(b)} = {num(inner)}. Then {var('g')}({num(inner)}) = ({num(inner)})<sup>2</sup> {MINUS} {c} = {num(val)}."
    return M(ADV, "Nonlinear functions", 2, prompt, expl, answer=ans(val))


def discriminant(rng):
    if rng.random() < 0.5:
        h = nz(rng, -9, 9)
        b = 2 * h
        c = h * h
        prompt = (f"{x}<sup>2</sup>{signed(b)}{x} + {var('c')} = 0<br><br>In the given equation, {var('c')} is a constant. "
                  f"If the equation has exactly one real solution, what is the value of {var('c')}?")
        expl = (f"Exactly one real solution means the discriminant is zero: ({num(b)})<sup>2</sup> {MINUS} 4(1)({var('c')}) = 0, "
                f"so {var('c')} = {b * b}/4 = {c}.")
        return M(ADV, "Nonlinear equations and systems", 3, prompt, expl, answer=ans(c))
    a = rng.randint(1, 6)
    b = nz(rng, -9, 9)
    c = nz(rng, -9, 9)
    D = b * b - 4 * a * c
    if D == 0:
        return discriminant(rng)
    n = "Exactly two" if D > 0 else "No real solutions"
    opts = ["Exactly two", "Exactly one", "No real solutions", "Infinitely many"]
    ch, i = mc(rng, n, [o for o in opts if o != n], fmt=str)
    prompt = f"{poly([a, b, c])} = 0<br><br>How many distinct real solutions does the given equation have?"
    expl = (f"Discriminant = {var('b')}<sup>2</sup> {MINUS} 4{var('a')}{var('c')} = ({num(b)})<sup>2</sup> {MINUS} 4({a})({num(c)}) = {num(D)}. "
            + ("It is positive, so there are two distinct real solutions." if D > 0 else "It is negative, so there are no real solutions."))
    return M(ADV, "Nonlinear equations and systems", 3, prompt, expl, choices=ch, answer=i)


def remainder(rng):
    a, b, c = nz(rng, -5, 5), nz(rng, -8, 8), rng.randint(-10, 10)
    k = nz(rng, -3, 3)
    p = lambda t: t ** 3 + a * t * t + b * t + c
    if rng.random() < 0.5:
        prompt = (f"{var('p')}({x}) = {poly([1, a, b, c])}<br><br>What is the remainder when {var('p')}({x}) is divided by {x}{signed(-k)}?")
        expl = f"By the remainder theorem, the remainder is {var('p')}({num(k)}) = ({num(k)})<sup>3</sup>{plus(a, f'({num(k)})<sup>2</sup>')}{plus(b, f'({num(k)})')}{signed(c)} = {num(p(k))}."
        return M(ADV, "Nonlinear functions", 3, prompt, expl, answer=ans(p(k)))
    r = nz(rng, -6, 6)
    prompt = (f"For a polynomial function {var('p')}, the value of {var('p')}({num(r)}) is 0. Which of the following must be a factor of {var('p')}({x})?")
    correct = f"{x}{signed(-r)}"
    wrong = [f"{x}{signed(r)}", f"{x}{signed(-r + 1)}", f"{x}{signed(-r - 1)}"]
    ch, i = mc(rng, correct, wrong, fmt=str)
    expl = f"If {var('p')}({var('a')}) = 0, then ({x} {MINUS} {var('a')}) is a factor. With {var('a')} = {num(r)}, the factor is {correct}."
    return M(ADV, "Nonlinear functions", 2, prompt, expl, choices=ch, answer=i)


def radical_eq(rng):
    b = rng.randint(2, 9)
    m = rng.choice([1, 2, 3])
    a = rng.randint(-10, 12)
    d = rng.randint(0, 6)
    # sqrt(m x + a) - d = b - d  -> m x + a = b^2
    if (b * b - a) % m:
        return radical_eq(rng)
    sol = (b * b - a) // m
    inner = poly([m, a])
    lhs = f"√({inner})" + (f" {MINUS} {d}" if d else "")
    prompt = f"{lhs} = {num(b - d)}<br><br>What is the solution to the given equation?"
    expl = (f"{'Add ' + str(d) + ' to both sides: ' if d else ''}√({inner}) = {b}. Square both sides: {inner} = {b * b}, "
            f"so {x} = {num(sol)}. Checking, √({b * b}) = {b}, so the solution is valid.")
    return M(ADV, "Nonlinear equations and systems", 2, prompt, expl, answer=ans(sol))


def diff_squares(rng):
    p, q = rng.randint(2, 7), rng.randint(1, 11)
    if math.gcd(p, q) != 1:
        return diff_squares(rng)
    v = rng.choice(["x", "y", "n"])
    vv = var(v)
    expr = poly([p * p, 0, -q * q], v)
    correct = f"({p}{vv} {MINUS} {q})({p}{vv} + {q})"
    wrong = [f"({p}{vv} {MINUS} {q})<sup>2</sup>", f"({p * p}{vv} {MINUS} {q})({vv} + {q})", f"({p}{vv} + {q})<sup>2</sup>"]
    ch, i = mc(rng, correct, wrong, fmt=str)
    prompt = f"Which expression is equivalent to {expr}?"
    expl = f"{expr} = ({p}{vv})<sup>2</sup> {MINUS} {q}<sup>2</sup>, a difference of squares, which factors as {correct}."
    return M(ADV, "Equivalent expressions", 1, prompt, expl, choices=ch, answer=i)


def transform(rng):
    a, b = rng.randint(-6, 6), rng.randint(-6, 6)
    h, k = nz(rng, -5, 5), nz(rng, -5, 5)
    prompt = (f"The point ({num(a)}, {num(b)}) lies on the graph of {y} = {var('f')}({x}) in the {x}{y}-plane. "
              f"If {var('g')}({x}) = {var('f')}({x}{signed(-h)}){signed(k)}, which point must lie on the graph of {y} = {var('g')}({x})?")
    pt = lambda u, w: f"({num(u)}, {num(w)})"
    correct = pt(a + h, b + k)
    wrong = [pt(a - h, b + k), pt(a + h, b - k), pt(a - h, b - k), pt(a + k, b + h)]
    ch, i = mc(rng, correct, wrong, fmt=str)
    expl = (f"Replacing {x} with {x}{signed(-h)} shifts the graph {abs(h)} unit{'s' if abs(h) != 1 else ''} {'right' if h > 0 else 'left'}, "
            f"and adding {num(k)} shifts it {abs(k)} unit{'s' if abs(k) != 1 else ''} {'up' if k > 0 else 'down'}. "
            f"So ({num(a)}, {num(b)}) moves to {correct}.")
    return M(ADV, "Nonlinear functions", 2, prompt, expl, choices=ch, answer=i)


def exp_values(rng):
    a = rng.choice([2, 3, 4, 5, 10])
    b = rng.choice([2, 3, 4])
    n = rng.randint(3, 4)
    prompt = (f"The function {var('f')} is defined by {var('f')}({x}) = {var('a')}({var('b')})<sup>{x}</sup>, where {var('a')} and {var('b')} are constants. "
              f"If {var('f')}(0) = {a} and {var('f')}(1) = {a * b}, what is the value of {var('f')}({n})?")
    val = a * b ** n
    expl = f"{var('f')}(0) = {var('a')} = {a}. {var('f')}(1) = {a}{var('b')} = {a * b}, so {var('b')} = {b}. Then {var('f')}({n}) = {a}({b})<sup>{n}</sup> = {val}."
    return M(ADV, "Nonlinear functions", 2, prompt, expl, answer=ans(val))


def expand_coef(rng):
    a, b, c, d = nz(rng, -5, 6), nz(rng, -9, 9), nz(rng, -5, 6), nz(rng, -9, 9)
    q = a * d + b * c
    prompt = (f"({poly([a, b])})({poly([c, d])}) = {var('p')}{x}<sup>2</sup> + {var('q')}{x} + {var('r')}<br><br>"
              f"In the given equation, {var('p')}, {var('q')}, and {var('r')} are constants. What is the value of {var('q')}?")
    expl = f"The {x}-terms come from the outer and inner products: ({num(a)})({num(d)}) + ({num(b)})({num(c)}) = {num(a * d)}{signed(b * c)} = {num(q)}."
    return M(ADV, "Equivalent expressions", 1, prompt, expl, answer=ans(q))


def zeros(rng):
    r1 = nz(rng, -8, 8)
    r2 = nz(rng, -8, 8)
    m = rng.choice([2, 3])
    c = nz(rng, -9, 9)
    if F(c, m).denominator == 1 or r1 == r2:
        return zeros(rng)
    prompt = (f"{var('f')}({x}) = ({x}{signed(-r1)})({x}{signed(-r2)})({m}{x}{signed(-c)})<br><br>"
              f"Which of the following is an {x}-intercept of the graph of {y} = {var('f')}({x})?")
    pt = lambda v: f"({num(v)}, 0)"
    correct = pt(F(c, m))
    wrong = [pt(F(-c, m)), pt(-r1), pt(c), pt(-r2)]
    ch, i = mc(rng, correct, wrong, fmt=str)
    if pt(r1) in ch and ch.index(pt(r1)) != i or pt(r2) in ch and ch.index(pt(r2)) != i:
        return zeros(rng)
    expl = (f"The {x}-intercepts occur where a factor equals 0: {x} = {num(r1)}, {x} = {num(r2)}, and {m}{x}{signed(-c)} = 0 → {x} = {num(F(c, m))}. "
            f"Only {correct} appears among the choices.")
    return M(ADV, "Nonlinear functions", 2, prompt, expl, choices=ch, answer=i)


def rational_simplify(rng):
    a = rng.randint(1, 9)
    k = rng.randint(2, 5)
    expr = f"({poly([k, 0, -k * a * a])}) / ({x} {MINUS} {a})"
    correct = poly([k, k * a])
    wrong = [poly([k, -k * a]), poly([1, a]), poly([k, k * a * a])]
    ch, i = mc(rng, correct, wrong, fmt=str)
    prompt = f"Which expression is equivalent to {expr}, for {x} &gt; {a}?"
    expl = f"Factor the numerator: {k}({x}<sup>2</sup> {MINUS} {a * a}) = {k}({x} {MINUS} {a})({x} + {a}). Cancel ({x} {MINUS} {a}) to get {k}({x} + {a}) = {correct}."
    return M(ADV, "Equivalent expressions", 2, prompt, expl, choices=ch, answer=i)


def nonlinear_system(rng):
    r1, r2 = rng.sample(range(-5, 7), 2)
    # y = x^2 + c intersects y = m x + b at x = r1, r2
    m = r1 + r2
    c = rng.randint(-6, 6)
    b = c - r1 * r2
    prompt = (f"{y} = {poly([1, 0, c])}<br>{y} = {poly([m, b])}<br><br>The graphs of the given equations intersect at two points. "
              f"What is the sum of the {x}-coordinates of the intersection points?")
    expl = (f"Set the equations equal: {poly([1, 0, c])} = {poly([m, b])}, so {poly([1, -m, c - b])} = 0. "
            f"The sum of the solutions is {MINUS}({num(-m)})/1 = {num(m)} (the solutions are {num(r1)} and {num(r2)}).")
    return M(ADV, "Nonlinear equations and systems", 3, prompt, expl, answer=ans(m))


# ------------------------------------------------ Problem-Solving and Data

def percent_change(rng):
    o = rng.choice([40, 50, 60, 80, 120, 150, 200, 250, 400, 500, 800])
    p = rng.choice([5, 10, 15, 20, 25, 30, 35, 40, 60, 75])
    up = rng.random() < 0.6
    n = o * (100 + p) // 100 if up else o * (100 - p) // 100
    if o * p % 100:
        return percent_change(rng)
    item = rng.choice(["The price of a jacket", "The number of students in a club", "A town's monthly water use, in thousands of gallons,",
                       "The attendance at a weekly concert"])
    prompt = f"{item} changed from {o} to {n}. By what percent did it {'increase' if up else 'decrease'}?"
    expl = f"Percent change = |{n} {MINUS} {o}| / {o} × 100 = {abs(n - o)}/{o} × 100 = {p}%."
    return M(PSD, "Percentages", 1, prompt, expl, answer=ans(p))


def successive_percent(rng):
    p = rng.choice([10, 20, 25, 30, 40, 50])
    q = rng.choice([10, 20, 25, 30, 40, 50])
    res = F(100 + p, 100) * F(100 - q, 100) * 100
    prompt = (f"The price of a bicycle was increased by {p}%. Later, the new price was decreased by {q}%. "
              f"The final price is what percent of the original price?")
    expl = f"Multiply the factors: {1 + p / 100:g} × {1 - q / 100:g} = {float(res) / 100:g}, so the final price is {dec(res)}% of the original."
    ch, i = mc(rng, res, [100 + p - q, 100 - p + q if p != q else 100 + p, F(100 + q, 100) * F(100 - p, 100) * 100 + (5 if p == q else 0)],
               fmt=lambda v: dec(v) + "%")
    return M(PSD, "Percentages", 2, prompt, expl, choices=ch, answer=i)


def percent_of(rng):
    a = rng.choice([10, 20, 25, 30, 40, 50, 60, 75, 80])
    b = rng.choice([10, 20, 25, 40, 50, 60, 80])
    n = rng.choice([200, 400, 500, 800, 1000, 1200, 2000])
    val = F(a * b * n, 10000)
    prompt = f"What is {a}% of {b}% of {n}?"
    expl = f"{b}% of {n} is {num(F(b * n, 100))}. Then {a}% of that is {num(val)}."
    return M(PSD, "Percentages", 1, prompt, expl, answer=ans(val))


def proportion(rng):
    a = rng.choice([2, 3, 4, 5, 6])
    b = rng.choice([12, 16, 18, 20, 24, 30])
    c = b * rng.choice([3, 5]) // 2
    val = F(a * c, b)
    ctx = rng.choice([
        ("A recipe uses {a} cups of flour to make {b} muffins.", "How many cups of flour are needed to make {c} muffins?"),
        ("A printer uses {a} cartridges to print {b} hundred pages.", "At this rate, how many cartridges are needed to print {c} hundred pages?"),
        ("On a map, {a} centimeters represent {b} kilometers.", "How many centimeters represent {c} kilometers?"),
    ])
    prompt = ctx[0].format(a=a, b=b) + " " + ctx[1].format(c=c)
    expl = f"Set up the proportion {a}/{b} = {var('n')}/{c}. Then {var('n')} = {a} × {c} / {b} = {num(val)}."
    return M(PSD, "Ratios, rates, proportional relationships, and units", 1, prompt, expl, answer=ans(val))


def unit_convert(rng):
    if rng.random() < 0.5:
        fps = 22 * rng.randint(1, 5)
        mph = fps * 15 // 22
        prompt = (f"A cyclist travels at a constant speed of {fps} feet per second. What is this speed in miles per hour? "
                  f"(1 mile = 5,280 feet)")
        expl = f"{fps} ft/s × 3,600 s/h ÷ 5,280 ft/mi = {fps * 3600:,} ÷ 5,280 = {mph} mi/h."
        return M(PSD, "Ratios, rates, proportional relationships, and units", 2, prompt, expl, answer=ans(mph))
    kmh = 18 * rng.randint(1, 8)
    ms = kmh * 5 // 18
    prompt = f"A train travels at {kmh} kilometers per hour. What is this speed in meters per second? (1 kilometer = 1,000 meters)"
    expl = f"{kmh} km/h × 1,000 m/km ÷ 3,600 s/h = {kmh * 1000:,} ÷ 3,600 = {ms} m/s."
    return M(PSD, "Ratios, rates, proportional relationships, and units", 2, prompt, expl, answer=ans(ms))


def mean_needed(rng):
    n = rng.randint(4, 6)
    scores = [rng.randint(70, 98) for _ in range(n)]
    target = rng.randint(82, 92)
    need = target * (n + 1) - sum(scores)
    if not 60 <= need <= 100:
        return mean_needed(rng)
    prompt = (f"A student's scores on the first {n} quizzes were {', '.join(map(str, scores))}. "
              f"What score does the student need on the next quiz so that the mean of all {n + 1} scores is exactly {target}?")
    expl = f"The total needed is {target} × {n + 1} = {target * (n + 1)}. The current total is {sum(scores)}, so the student needs {target * (n + 1)} {MINUS} {sum(scores)} = {need}."
    return M(PSD, "One-variable data: distributions and measures of center and spread", 2, prompt, expl, answer=ans(need))


def median_q(rng):
    n = rng.choice([7, 8, 9, 10])
    data = [rng.randint(2, 30) for _ in range(n)]
    s = sorted(data)
    med = F(s[n // 2]) if n % 2 else F(s[n // 2 - 1] + s[n // 2], 2)
    prompt = f"The numbers of books read by {n} members of a book club last year were: {', '.join(map(str, data))}. What is the median of the data?"
    expl = (f"Sort the data: {', '.join(map(str, s))}. "
            + (f"With {n} values, the median is the middle (#{n // 2 + 1}) value, {dec(med)}." if n % 2
               else f"With {n} values, the median is the mean of the two middle values: ({s[n // 2 - 1]} + {s[n // 2]})/2 = {dec(med)}."))
    return M(PSD, "One-variable data: distributions and measures of center and spread", 1, prompt, expl, answer=dec(med))


def mean_vs_median(rng):
    n = rng.choice([5, 6, 7])
    base = sorted(rng.randint(10, 30) for _ in range(n - 1))
    out = rng.choice([True, False])
    extra = rng.randint(70, 120) if out else rng.randint(0, 3)
    data = base + [extra]
    s = sorted(data)
    mean = F(sum(data), n)
    med = F(s[n // 2]) if n % 2 else F(s[n // 2 - 1] + s[n // 2], 2)
    if mean == med or (mean > med) != out:
        return mean_vs_median(rng)
    rng.shuffle(data)
    correct = "The mean is greater than the median." if mean > med else "The mean is less than the median."
    opts = ["The mean is greater than the median.", "The mean is less than the median.",
            "The mean is equal to the median.", "The relationship cannot be determined from the data."]
    ch, i = mc(rng, correct, [o for o in opts if o != correct], fmt=str)
    prompt = f"A data set consists of the values {', '.join(map(str, data))}. Which statement about the mean and median of the data set is true?"
    expl = (f"Mean = {sum(data)}/{n} = {float(mean):.2f}. Sorted: {', '.join(map(str, s))}; median = {dec(med)}. "
            f"The {'large' if out else 'small'} value {extra} pulls the mean {'up' if out else 'down'}, so {correct[0].lower() + correct[1:]}")
    return M(PSD, "One-variable data: distributions and measures of center and spread", 2, prompt, expl, choices=ch, answer=i)


def two_way(rng):
    rows = rng.choice([("Juniors", "Seniors"), ("Freshmen", "Sophomores"), ("Morning shift", "Evening shift")])
    cols = rng.choice([("Prefer tea", "Prefer coffee"), ("Walk to school", "Ride the bus"), ("Chose art", "Chose music")])
    t = [[rng.randint(8, 60) for _ in range(2)] for _ in range(2)]
    r, c = rng.randint(0, 1), rng.randint(0, 1)
    colsum = t[0][c] + t[1][c]
    p = F(t[r][c], colsum)
    head = f"<tr><th></th><th>{cols[0]}</th><th>{cols[1]}</th><th>Total</th></tr>"
    body = "".join(f"<tr><th>{rows[i]}</th><td>{t[i][0]}</td><td>{t[i][1]}</td><td>{sum(t[i])}</td></tr>" for i in range(2))
    tot = f"<tr><th>Total</th><td>{t[0][0] + t[1][0]}</td><td>{t[0][1] + t[1][1]}</td><td>{sum(map(sum, t))}</td></tr>"
    table = f"<table class='data'>{head}{body}{tot}</table>"
    prompt = (f"{table}The table summarizes survey responses from a group of people. If one person is selected at random from those in the "
              f"“{cols[c]}” column, what is the probability that the person is in the “{rows[r]}” group?")
    expl = f"Restrict to the “{cols[c]}” column, which has {colsum} people. Of these, {t[r][c]} are “{rows[r]},” so the probability is {t[r][c]}/{colsum}" + (f" = {num(p)}." if p.denominator != colsum else ".")
    fmt = lambda v: f"{v[0]}/{v[1]}"
    total = sum(map(sum, t))
    ch, i = mc(rng, (t[r][c], colsum), [(t[r][c], total), (t[r][c], sum(t[r])), (colsum, total), (t[1 - r][c], colsum)], fmt=fmt,
               filler=lambda k: (t[r][c], colsum + k))
    return M(PSD, "Probability and conditional probability", 2, prompt, expl, choices=ch, answer=i)


def rate_time(rng):
    v = rng.choice([30, 40, 45, 48, 50, 60, 72])
    t = rng.choice([2, 3, 4])
    d = v * t
    d2 = rng.choice([v // 2, v * 3 // 2, v * 5 // 2, v // 3 * 2 if v % 3 == 0 else v * 2])
    mins = F(d2 * 60, v)
    if mins.denominator != 1:
        return rate_time(rng)
    prompt = f"A bus travels {d} miles in {t} hours at a constant speed. At this speed, how many minutes will it take the bus to travel {d2} miles?"
    expl = f"Speed = {d}/{t} = {v} miles per hour. Time = {d2}/{v} hours = {num(F(d2, v))} × 60 = {num(mins)} minutes."
    return M(PSD, "Ratios, rates, proportional relationships, and units", 1, prompt, expl, answer=ans(mins))


def area_percent(rng):
    p = rng.choice([10, 20, 25, 30, 40, 50])
    q = rng.choice([10, 20, 25, 30, 40, 50])
    res = F((100 + p) * (100 - q), 100) - 100
    if res == 0:
        return area_percent(rng)
    prompt = (f"The length of a rectangle is increased by {p}%, and the width is decreased by {q}%. "
              f"By what percent does the area of the rectangle change?")
    kind = "increase" if res > 0 else "decrease"
    correct = f"{num(abs(res))}% {kind}"
    opts = [f"{abs(p - q)}% {'increase' if p > q else 'decrease'}" if p != q else f"{p}% decrease", f"{num(abs(res) + 5)}% {kind}",
            f"{num(abs(res))}% {'decrease' if res > 0 else 'increase'}", "No change"]
    ch, i = mc(rng, correct, opts, fmt=str)
    expl = f"New area = (1 + {p / 100:g})(1 {MINUS} {q / 100:g}) × original = {float(1 + res / 100):g} × original, a {correct}."
    return M(PSD, "Percentages", 2, prompt, expl, choices=ch, answer=i)


def scatter_predict(rng):
    m = F(rng.choice([5, 8, 12, 15, 25]), 10)
    b = rng.randint(5, 40)
    xv = rng.randint(10, 40)
    pred = m * xv + b
    ctx = rng.choice([
        ("the number of hours a student studied, {x}, and the student's score improvement, {y}, in points"),
        ("the temperature, {x}, in degrees Fahrenheit, and the number of iced drinks sold, {y}, at a café"),
        ("the age of a tree, {x}, in years, and its trunk diameter, {y}, in centimeters"),
    ])
    prompt = (f"A scatterplot shows the relationship between {ctx.format(x=x, y=y)}. The line of best fit is "
              f"{y} = {float(m):g}{x} + {b}. Based on the line of best fit, what is the predicted value of {y} when {x} = {xv}?")
    expl = f"Substitute: {float(m):g}({xv}) + {b} = {float(m * xv):g} + {b} = {float(pred):g}."
    return M(PSD, "Two-variable data: models and scatterplots", 1, prompt, expl, answer=f"{float(pred):g}")


# --------------------------------------------- Geometry and Trigonometry

TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)]


def pythag(rng):
    a, b, c = rng.choice(TRIPLES)
    k = rng.choice([1, 1, 2, 3]) if c < 20 else 1
    a, b, c = a * k, b * k, c * k
    if rng.random() < 0.5:
        prompt = f"A right triangle has legs of length {a} and {b}. What is the length of the hypotenuse?"
        expl = f"{a}<sup>2</sup> + {b}<sup>2</sup> = {a * a} + {b * b} = {c * c}, so the hypotenuse is √{c * c} = {c}."
        return M(GEO, "Right triangles and trigonometry", 1, prompt, expl, answer=ans(c))
    prompt = f"A right triangle has a hypotenuse of length {c} and one leg of length {a}. What is the length of the other leg?"
    expl = f"{c}<sup>2</sup> {MINUS} {a}<sup>2</sup> = {c * c} {MINUS} {a * a} = {b * b}, so the other leg is √{b * b} = {b}."
    return M(GEO, "Right triangles and trigonometry", 1, prompt, expl, answer=ans(b))


def circle_measure(rng):
    r = rng.randint(2, 15)
    pi = "π"
    kind = rng.choice(["c2a", "a2c", "d2a"])
    if kind == "c2a":
        prompt = f"The circumference of a circle is {2 * r}{pi}. What is the area of the circle?"
        expl = f"{2 * r}{pi} = 2{pi}{var('r')}, so {var('r')} = {r}. Area = {pi}{var('r')}<sup>2</sup> = {r * r}{pi}."
        ch, i = mc(rng, r * r, [2 * r, 4 * r * r, r], fmt=lambda v: f"{v}{pi}")
    elif kind == "a2c":
        prompt = f"The area of a circle is {r * r}{pi} square units. What is the circumference of the circle, in units?"
        expl = f"{pi}{var('r')}<sup>2</sup> = {r * r}{pi}, so {var('r')} = {r}. Circumference = 2{pi}{var('r')} = {2 * r}{pi}."
        ch, i = mc(rng, 2 * r, [r, r * r, 4 * r], fmt=lambda v: f"{v}{pi}")
    else:
        prompt = f"A circle has a diameter of {2 * r} centimeters. What is the area of the circle, in square centimeters?"
        expl = f"The radius is {2 * r}/2 = {r}. Area = {pi}({r})<sup>2</sup> = {r * r}{pi}."
        ch, i = mc(rng, r * r, [4 * r * r, 2 * r, r], fmt=lambda v: f"{v}{pi}")
    return M(GEO, "Circles", 1, prompt, expl, choices=ch, answer=i)


def circle_eq(rng):
    h, k = nz(rng, -8, 8), nz(rng, -8, 8)
    r = rng.randint(2, 9)
    D, E, Fc = -2 * h, -2 * k, h * h + k * k - r * r
    eq = f"{x}<sup>2</sup>{signed(D)}{x} + {y}<sup>2</sup>{signed(E)}{y}{signed(Fc)} = 0"
    if rng.random() < 0.5:
        prompt = f"The equation of a circle in the {x}{y}-plane is {eq}. What is the radius of the circle?"
        expl = (f"Complete the square: ({x}{signed(-h)})<sup>2</sup> + ({y}{signed(-k)})<sup>2</sup> = "
                f"{num(-Fc)} + {h * h} + {k * k} = {r * r}. The radius is √{r * r} = {r}.")
        return M(GEO, "Circles", 3, prompt, expl, answer=ans(r))
    prompt = f"The equation of a circle in the {x}{y}-plane is {eq}. What are the coordinates of the center of the circle?"
    pt = lambda a, b: f"({num(a)}, {num(b)})"
    ch, i = mc(rng, pt(h, k), [pt(-h, -k), pt(D, E), pt(k, h), pt(-h, k)], fmt=str)
    expl = (f"Complete the square: ({x}{signed(-h)})<sup>2</sup> + ({y}{signed(-k)})<sup>2</sup> = {r * r}. "
            f"The center is {pt(h, k)}.")
    return M(GEO, "Circles", 3, prompt, expl, choices=ch, answer=i)


def similar(rng):
    a = rng.randint(3, 12)
    s = rng.choice([F(3, 2), 2, 3, F(5, 2), F(4, 3)])
    b = rng.randint(4, 15)
    d = a * s
    e = b * s
    if d.denominator != 1 if isinstance(d, F) else False:
        return similar(rng)
    prompt = (f"Triangle {var('ABC')} is similar to triangle {var('DEF')}, where {var('A')}, {var('B')}, and {var('C')} correspond to "
              f"{var('D')}, {var('E')}, and {var('F')}, respectively. If {var('AB')} = {a}, {var('DE')} = {num(d)}, and {var('BC')} = {b}, what is the length of {var('EF')}?")
    expl = f"The scale factor is {var('DE')}/{var('AB')} = {num(d)}/{a} = {num(F(d) / a)}. So {var('EF')} = {b} × {num(F(d) / a)} = {num(e)}."
    return M(GEO, "Lines, angles, and triangles", 1, prompt, expl, answer=ans(e))


def trig_ratio(rng):
    a, b, c = rng.choice(TRIPLES[:4])
    func = rng.choice(["sin", "cos", "tan"])
    vals = {"sin": F(a, c), "cos": F(b, c), "tan": F(a, b)}
    prompt = (f"In right triangle {var('PQR')}, angle {var('R')} is a right angle, {var('QR')} = {a}, {var('PR')} = {b}, and "
              f"{var('PQ')} = {c}. What is the value of {func}({var('P')})?")
    desc = {"sin": f"opposite/hypotenuse = {var('QR')}/{var('PQ')}", "cos": f"adjacent/hypotenuse = {var('PR')}/{var('PQ')}",
            "tan": f"opposite/adjacent = {var('QR')}/{var('PR')}"}[func]
    expl = f"For angle {var('P')}, the opposite side is {var('QR')} = {a}, the adjacent side is {var('PR')} = {b}, and the hypotenuse is {c}. {func}({var('P')}) = {desc} = {num(vals[func])}."
    wrong = [v for k, v in vals.items() if k != func] + [F(c, a), F(b, a)]
    ch, i = mc(rng, vals[func], wrong)
    return M(GEO, "Right triangles and trigonometry", 2, prompt, expl, choices=ch, answer=i)


def cofunction(rng):
    a, b, c = rng.choice(TRIPLES[:4])
    ang = rng.randint(20, 70)
    if rng.random() < 0.5:
        prompt = (f"In a right triangle, the two acute angles measure {var('x')}° and {var('y')}°. If sin({x}°) = {a}/{c}, "
                  f"what is the value of cos({y}°)?")
        expl = f"Because {x} + {y} = 90, the side opposite the {x}° angle is adjacent to the {y}° angle. So cos({y}°) = sin({x}°) = {a}/{c}."
        ch, i = mc(rng, F(a, c), [F(b, c), F(c, a), F(a, b)])
        return M(GEO, "Right triangles and trigonometry", 2, prompt, expl, choices=ch, answer=i)
    k = rng.randint(2, 8)
    prompt = (f"sin({ang}°) = cos(({var('k')} + {k})°)<br><br>"
              f"If 0 &lt; {var('k')} + {k} &lt; 90, what is the value of {var('k')}?")
    val = 90 - ang - k
    expl = f"sin(θ) = cos(90° {MINUS} θ). So {var('k')} + {k} = 90 {MINUS} {ang} = {90 - ang}, and {var('k')} = {val}."
    return M(GEO, "Right triangles and trigonometry", 2, prompt, expl, answer=ans(val))


def volume(rng):
    kind = rng.choice(["cyl", "prism", "sphere", "cone"])
    if kind == "cyl":
        r, h = rng.randint(2, 8), rng.randint(3, 12)
        prompt = f"A right circular cylinder has a radius of {r} inches and a height of {h} inches. The volume of the cylinder is {var('k')}π cubic inches. What is the value of {var('k')}?"
        val = r * r * h
        expl = f"V = π{var('r')}<sup>2</sup>{var('h')} = π({r})<sup>2</sup>({h}) = {val}π, so {var('k')} = {val}."
    elif kind == "prism":
        l, w, h = rng.randint(3, 15), rng.randint(2, 10), rng.randint(2, 9)
        V = l * w * h
        prompt = f"A rectangular box has a volume of {V} cubic centimeters. Its length is {l} centimeters and its width is {w} centimeters. What is its height, in centimeters?"
        val = h
        expl = f"V = ℓwh, so {V} = {l}({w}){var('h')} = {l * w}{var('h')}, and {var('h')} = {V}/{l * w} = {h}."
    elif kind == "sphere":
        r = 3 * rng.randint(1, 4)
        val = 4 * r ** 3 // 3
        prompt = f"A sphere has a radius of {r} meters. The volume of the sphere is {var('k')}π cubic meters. What is the value of {var('k')}?"
        expl = f"V = (4/3)π{var('r')}<sup>3</sup> = (4/3)π({r})<sup>3</sup> = (4/3)({r ** 3})π = {val}π, so {var('k')} = {val}."
    else:
        r, h = rng.randint(2, 9), 3 * rng.randint(1, 5)
        val = r * r * h // 3
        prompt = f"A right circular cone has a radius of {r} feet and a height of {h} feet. Its volume is {var('k')}π cubic feet. What is the value of {var('k')}?"
        expl = f"V = (1/3)π{var('r')}<sup>2</sup>{var('h')} = (1/3)π({r * r})({h}) = {val}π, so {var('k')} = {val}."
    return M(GEO, "Area and volume", 1 if kind == "prism" else 2, prompt, expl, answer=ans(val))


def angles(rng):
    kind = rng.choice(["triangle", "parallel", "supp"])
    if kind == "triangle":
        a, b = rng.randint(2, 4), rng.randint(1, 3)
        c = rng.randint(30, 70)
        xs = rng.randint(10, 25)
        d = 180 - (a * xs + b * xs) - c
        if d <= 5:
            return angles(rng)
        # angles: a x, b x + d, c
        prompt = (f"In a triangle, the measures of the three angles are {a}{x}°, ({coef(b, x)} + {d})°, and {c}°. What is the value of {x}?")
        expl = f"The angles sum to 180: {a}{x} + {coef(b, x)} + {d} + {c} = 180, so {a + b}{x} = {180 - d - c} and {x} = {xs}."
        return M(GEO, "Lines, angles, and triangles", 1, prompt, expl, answer=ans(xs))
    if kind == "parallel":
        xs = rng.randint(8, 30)
        a, c = rng.randint(2, 4), rng.randint(5, 7)
        b = (c - a) * xs  # alternate interior angles: a x + b = c x
        if c * xs >= 180:
            return angles(rng)
        prompt = (f"Two parallel lines are cut by a transversal. Two alternate interior angles measure ({a}{x}{signed(b)})° and {c}{x}°. "
                  f"What is the value of {x}?")
        expl = f"Alternate interior angles are congruent: {a}{x} + {b} = {c}{x}, so {b} = {coef(c - a, x)} and {x} = {xs}."
        return M(GEO, "Lines, angles, and triangles", 2, prompt, expl, answer=ans(xs))
    xs = rng.randint(15, 30)
    a, b = rng.randint(2, 4), rng.randint(1, 3)
    d = 180 - (a + b) * xs
    if d <= 0:
        return angles(rng)
    prompt = (f"Two angles form a linear pair. Their measures are {a}{x}° and ({coef(b, x)} + {d})°. What is the value of {x}?")
    expl = f"Angles in a linear pair are supplementary: {a}{x} + {coef(b, x)} + {d} = 180, so {a + b}{x} = {180 - d} and {x} = {xs}."
    return M(GEO, "Lines, angles, and triangles", 1, prompt, expl, answer=ans(xs))


def radians(rng):
    if rng.random() < 0.5:
        deg = rng.choice([30, 45, 60, 120, 135, 150, 210, 225, 240, 270, 300, 315, 330])
        k = F(deg, 180)
        prompt = f"What is the measure of a {deg}° angle in radians?"
        expl = f"Multiply by π/180: {deg} × π/180 = {pi_frac(k)}."
        ch, i = mc(rng, k, [F(180, deg), F(deg, 360), k * 2], fmt=pi_frac,
                   filler=lambda t: k + F(t, 4))
        return M(GEO, "Circles", 2, prompt, expl, choices=ch, answer=i)
    r = rng.randint(3, 12)
    deg = rng.choice([30, 40, 45, 60, 72, 90, 120, 150])
    arc = F(2 * r * deg, 360)
    prompt = (f"A circle has a radius of {r}. A central angle of {deg}° intercepts an arc of length {var('k')}π. "
              f"What is the value of {var('k')}?")
    expl = f"Arc length = (central angle / 360) × 2π{var('r')} = ({deg}/360)(2π)({r}) = {pi_frac(arc)}, so {var('k')} = {num(arc)}."
    return M(GEO, "Circles", 2, prompt, expl, answer=ans(arc))


def special_right(rng):
    s = rng.randint(2, 12)
    kind = rng.choice(["45", "30long", "30hyp"])
    if kind == "45":
        prompt = f"An isosceles right triangle has legs of length {s}. What is the length of the hypotenuse?"
        correct = f"{s}√2"
        wrong = [f"{s}√3", f"{2 * s}", f"{s}√2/2"]
        expl = f"In a 45°-45°-90° triangle, the hypotenuse is √2 times a leg: {s}√2."
    elif kind == "30long":
        prompt = f"In a 30°-60°-90° triangle, the side opposite the 30° angle has length {s}. What is the length of the side opposite the 60° angle?"
        correct = f"{s}√3"
        wrong = [f"{2 * s}", f"{s}√2", f"{s}√3/3"]
        expl = f"The sides of a 30°-60°-90° triangle are in the ratio 1 : √3 : 2. The side opposite 60° is {s}√3."
    else:
        prompt = f"In a 30°-60°-90° triangle, the hypotenuse has length {2 * s}. What is the length of the side opposite the 60° angle?"
        correct = f"{s}√3"
        wrong = [f"{s}", f"{2 * s}√3", f"{s}√2"]
        expl = f"The shorter leg is half the hypotenuse, {s}. The longer leg (opposite 60°) is {s}√3."
    ch, i = mc(rng, correct, wrong, fmt=str)
    return M(GEO, "Right triangles and trigonometry", 2, prompt, expl, choices=ch, answer=i)


def area_shapes(rng):
    kind = rng.choice(["tri", "rect", "trap"])
    if kind == "tri":
        b, h = 2 * rng.randint(2, 10), rng.randint(3, 14)
        prompt = f"A triangle has a base of {b} units and a height of {h} units. What is the area of the triangle, in square units?"
        val = b * h // 2
        expl = f"Area = (1/2)(base)(height) = (1/2)({b})({h}) = {val}."
    elif kind == "rect":
        w = rng.randint(3, 12)
        l = w + rng.randint(2, 9)
        P = 2 * (l + w)
        prompt = f"A rectangle has a perimeter of {P} meters, and its length is {l - w} meters longer than its width. What is the area of the rectangle, in square meters?"
        val = l * w
        expl = f"Let the width be {var('w')}. Then 2({var('w')} + {var('w')} + {l - w}) = {P}, so {var('w')} = {w} and the length is {l}. Area = {l} × {w} = {val}."
    else:
        a, b, h = rng.randint(3, 10), rng.randint(11, 20), 2 * rng.randint(2, 7)
        prompt = f"A trapezoid has parallel sides of length {a} and {b} and a height of {h}. What is the area of the trapezoid?"
        val = (a + b) * h // 2
        expl = f"Area = (1/2)({var('b')}<sub>1</sub> + {var('b')}<sub>2</sub>){var('h')} = (1/2)({a} + {b})({h}) = {val}."
    return M(GEO, "Area and volume", 1 if kind != "rect" else 2, prompt, expl, answer=ans(val))


TEMPLATES = {
    # Algebra (~90)
    linear_solve: 8, linear_distribute: 8, slope_two_points: 7, y_intercept: 7, perpendicular: 7,
    system_solve: 9, system_special: 7, inequality_word: 7, interpret_linear: 10, linear_from_values: 6,
    build_equation: 6, infinite_solutions: 5, abs_value: 5,
    # Advanced math (~85)
    quad_positive_root: 6, quad_sum_product: 5, vertex: 7, exponent_rules: 5, rational_exponent: 4,
    exp_interpret: 8, exp_build: 6, composition: 6, discriminant: 6, remainder: 5, radical_eq: 5,
    diff_squares: 4, transform: 5, exp_values: 4, expand_coef: 5, zeros: 4, rational_simplify: 3, nonlinear_system: 4,
    # PSDA (~40)
    percent_change: 5, successive_percent: 4, percent_of: 3, proportion: 4, unit_convert: 4, mean_needed: 4,
    median_q: 3, mean_vs_median: 3, two_way: 5, rate_time: 3, area_percent: 2, scatter_predict: 3,
    # Geometry & trig (~40)
    pythag: 5, circle_measure: 4, circle_eq: 5, similar: 4, trig_ratio: 4, cofunction: 4, volume: 5,
    angles: 5, radians: 4, special_right: 3, area_shapes: 3,
}


# ------------------------------------------------------- added templates

def exp_equation(rng):
    base = rng.choice([2, 3, 5])
    k = rng.choice([2, 3]) if base != 5 else 2
    big = base ** k
    p = rng.randint(1, 4)
    sol = rng.randint(-3, 6)
    q = rng.randint(-5, 5)
    r = (p * sol + q)
    if r % k:
        return exp_equation(rng)
    m = r // k
    if m in (0, 1):
        return exp_equation(rng)
    prompt = (f"{base}<sup>{poly([p, q])}</sup> = {big}<sup>{num(m)}</sup><br><br>What value of {x} satisfies the given equation?")
    expl = (f"Rewrite {big} as {base}<sup>{k}</sup>: {big}<sup>{num(m)}</sup> = {base}<sup>{num(k * m)}</sup>. "
            f"Set the exponents equal: {poly([p, q])} = {num(k * m)}, so {x} = {num(sol)}.")
    return M(ADV, "Nonlinear equations and systems", 2, prompt, expl, answer=ans(sol))


def sector_area(rng):
    r = rng.randint(2, 12)
    deg = rng.choice([30, 40, 45, 60, 72, 90, 120, 135, 150, 240, 270])
    area = F(deg * r * r, 360)
    prompt = (f"A circle has a radius of {r}. What is the area of a sector of the circle with a central angle of {deg}°? "
              f"(The area is {var('k')}π. Enter the value of {var('k')}.)")
    expl = f"Sector area = ({deg}/360)π{var('r')}<sup>2</sup> = ({deg}/360)({r * r})π = {pi_frac(area)}, so {var('k')} = {num(area)}."
    return M(GEO, "Circles", 2, prompt, expl, answer=ans(area))


def percent_what(rng):
    whole = rng.choice([40, 50, 80, 120, 150, 200, 250, 400, 500, 640, 800])
    pct = rng.choice([5, 10, 12, 15, 20, 25, 30, 35, 40, 45, 60, 75, 80, 125, 150])
    part = F(whole * pct, 100)
    if part.denominator != 1:
        return percent_what(rng)
    ctx = rng.choice([
        f"A school has {whole} students, and {part} of them play an instrument.",
        f"Of the {whole} seeds a gardener planted, {part} sprouted.",
        f"A store ordered {whole} notebooks and has sold {part} of them.",
    ]) if pct <= 100 else f"Last year a library lent {whole} e-books in March. This March it lent {part}."
    q = ("What percent of the total is this number?" if pct <= 100
         else "This year's number is what percent of last year's number?")
    prompt = f"{ctx} {q}"
    expl = f"{part}/{whole} = {pct / 100:g} = {pct}%."
    return M(PSD, "Percentages", 1, prompt, expl, answer=ans(pct))


def linear_table(rng):
    m = nz(rng, -5, 6)
    b = rng.randint(-9, 12)
    xs = sorted(rng.sample(range(-2, 7), 3))
    rows = "".join(f"<tr><td>{num(v)}</td><td>{num(m * v + b)}</td></tr>" for v in xs)
    table = f"<table class='data'><tr><th>{x}</th><th>{var('f')}({x})</th></tr>{rows}</table>"
    prompt = f"{table}The table shows three values of {x} and their corresponding values of the linear function {var('f')}. Which equation defines {var('f')}?"
    fx = f"{var('f')}({x}) = "
    correct = fx + poly([m, b])
    wrong = [fx + poly([b, m]) if b != 0 else fx + poly([m, b + 2]), fx + poly([-m, b]), fx + poly([m, b + m]), fx + poly([m + 1, b])]
    ch, i = mc(rng, correct, wrong, fmt=str)
    expl = (f"Slope = change in {var('f')}({x}) ÷ change in {x} = ({num(m * xs[1] + b)} {MINUS} {par(m * xs[0] + b)}) ÷ ({num(xs[1])} {MINUS} {par(xs[0])}) = {num(m)}. "
            f"Using ({num(xs[0])}, {num(m * xs[0] + b)}): {var('b')} = {num(m * xs[0] + b)} {MINUS} {par(m)}({num(xs[0])}) = {num(b)}. So {correct}.")
    return M(ALG, "Linear functions", 2, prompt, expl, choices=ch, answer=i)


TEMPLATES.update({exp_equation: 5, sector_area: 5, percent_what: 5, linear_table: 5})
