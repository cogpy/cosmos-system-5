"""
The seven operations that make rooted trees, and what each does to the others.

    python3 -m torch_nnn.operations            # the 49 laws

Campbell's terms are the rooted trees, and all of them come from one equation:

    T = X . E(T)        a centre, set apart, holding any collection of such things
    E' = E, E(0) = 1    what "any collection" means: take one away and a collection is left

Written out in full it uses seven operations:

    1    nothing, the empty space
    X    one centre, marked off
    .    two things side by side
    +    one thing or another
    '    a thing with one place left open
    o    a whole put in at every centre
    mu   a rule applied to its own results

These are the standard operations on combinatorial species (Joyal 1981). A species is
given here by its counts: a[n] is how many of its structures there are on n labelled
points. That is enough to check an equation, though not to prove it. Every law below is
in the textbooks or follows from one that is.

The table
---------
One recipe fills all 49 cells, so that no cell is chosen to suit a name:

    apply the column's operation to what the row's operation makes

What the rows make:                    What the columns do to it, S:

    1    the empty structure               1    S on no points at all
    X    one centre                        X    X . S,  a new centre round it
    .    F . G                             .    S . H,  an H beside it
    +    F + G                             +    S + H,  or an H instead
    '    F'                                '    S',     one place opened in it
    o    F(G)                              o    S(H),   an H put in at every centre
    mu   A, where A = X . F(A)             mu   B, where B = X . S(B)

F, G, H and K are any species. Where a law needs H to be made in the same way as S, such
as H = K(G), it says so.
"""

from math import comb, factorial
from typing import Callable, Dict, NamedTuple, Tuple

ORDER = 8                       # counts are kept for 0 to 7 points
Counts = Tuple[int, ...]

ZERO: Counts = (0,) * ORDER
ONE: Counts = (1,) + (0,) * (ORDER - 1)
X: Counts = (0, 1) + (0,) * (ORDER - 2)
E: Counts = (1,) * ORDER        # collections: one on any set of points


# --- the operations -------------------------------------------------------------

def plus(f: Counts, g: Counts) -> Counts:
    return tuple(a + b for a, b in zip(f, g))


def times(f: Counts, g: Counts) -> Counts:
    """Share the points out between an F and a G."""
    return tuple(sum(comb(n, k) * f[k] * g[n - k] for k in range(n + 1)) for n in range(ORDER))


def opened(f: Counts) -> Counts:
    """F': an F with one of its points taken as the open place. The last count is not known."""
    return f[1:] + (0,)


def put_in(f: Counts, g: Counts) -> Counts:
    """F(G): split the points into groups, a G on each group and an F on the groups."""
    if g[0]:
        raise ValueError('only a species with nothing on no points can be put in')
    out, power = [0] * ORDER, ONE
    for k in range(ORDER):
        out = [a + f[k] * p // factorial(k) for a, p in zip(out, power)]
        power = times(power, g)
    return tuple(out)


def grown(f: Counts) -> Counts:
    """A = X . F(A): trees in which what each centre holds is arranged by F."""
    a = ZERO
    for _ in range(ORDER):
        a = times(X, put_in(f, a))
    return a


OPERATIONS = ('1', 'X', '·', '+', '′', '∘', 'μ')
MEANING = {'1': 'existence', 'X': 'distinction', '·': 'conjunction', '+': 'disjunction',
           '′': 'transition', '∘': 'closure', 'μ': 'recursion'}


# --- the laws -------------------------------------------------------------------

class Law(NamedTuple):
    formula: str
    words: str
    sides: Callable[[Counts, Counts, Counts, Counts], Tuple[Counts, Counts]]
    exact: int = ORDER          # how many counts can be compared; opening a place costs one


def _at_nothing(f: Counts) -> Counts:
    return (f[0],) + (0,) * (ORDER - 1)


def _number(n: int) -> Counts:
    return (n,) + (0,) * (ORDER - 1)


def _path(f: Counts) -> Counts:
    """1 / (1 - f): any number of f's in a row."""
    out = ONE
    for _ in range(ORDER):
        out = plus(ONE, times(f, out))
    return out


def _solve(step: Callable[[Counts], Counts], start: Counts = ZERO) -> Counts:
    out = start
    for _ in range(ORDER + 1):
        out = step(out)
    return out


# LAWS[column][row]. F and G are what the row works on, H and K what the column adds.
LAWS: Dict[str, Dict[str, Law]] = {
    '1': {
        '1': Law('1(∅) = 1', 'Given nothing, there is one thing to have: nothing.',
                 lambda f, g, h, k: (_at_nothing(ONE), ONE)),
        'X': Law('X(∅) = 0', 'Given nothing, no single point can be marked off.',
                 lambda f, g, h, k: (_at_nothing(X), ZERO)),
        '·': Law('(F·G)(∅) = F(∅)·G(∅)', 'Given nothing, two things side by side are what each is by itself on nothing, taken together.',
                 lambda f, g, h, k: (_at_nothing(times(f, g)), _number(f[0] * g[0]))),
        '+': Law('(F+G)(∅) = F(∅)+G(∅)', 'Given nothing, a choice of two things is still a choice of two.',
                 lambda f, g, h, k: (_at_nothing(plus(f, g)), _number(f[0] + g[0]))),
        '′': Law('F′(∅) = F on one point', 'Given nothing, a thing with an open place is the thing on a single point.',
                 lambda f, g, h, k: (_at_nothing(opened(f)), _number(f[1]))),
        '∘': Law('F(G)(∅) = F(∅)', 'Given nothing to fill it with, the outer form is left by itself.',
                 lambda f, g, h, k: (_at_nothing(put_in(f, g)), _at_nothing(f))),
        'μ': Law('A(∅) = 0', 'Given nothing, nothing can grow.',
                 lambda f, g, h, k: (_at_nothing(grown(f)), ZERO)),
    },
    'X': {
        '1': Law('X·1 = X', 'A mark round nothing is one bare point.',
                 lambda f, g, h, k: (times(X, ONE), X)),
        'X': Law('X·X = X²', 'A mark round a mark is two points, told apart as outer and inner.',
                 lambda f, g, h, k: (times(X, X), (0, 0, 2) + (0,) * (ORDER - 3))),
        '·': Law('X·(F·G) = (X·F)·G', 'A new point round two things side by side can be taken as belonging to either one.',
                 lambda f, g, h, k: (times(X, times(f, g)), times(times(X, f), g))),
        '+': Law('X·(F+G) = X·F + X·G', 'A new point round a choice is a choice between two marked things.',
                 lambda f, g, h, k: (times(X, plus(f, g)), plus(times(X, f), times(X, g)))),
        '′': Law('X·F′ = F with one point picked out', 'A point set in the open place is a thing with one of its own points singled out.',
                 lambda f, g, h, k: (times(X, opened(f)), tuple(n * a for n, a in enumerate(f)))),
        '∘': Law('X·F(G) = one more level', 'A new point outside a filled form adds one level above everything in it.',
                 lambda f, g, h, k: (times(X, put_in(f, g)), tuple(n * a for n, a in enumerate((0,) + put_in(f, g)[:-1])))),
        'μ': Law('X·A = what holds exactly one A', 'A new point round a grown thing gives a thing with a single way in.',
                 lambda f, g, h, k: (times(X, grown(f)), times(X, put_in(X, times(X, put_in(f, grown(f))))))),
    },
    '·': {
        '1': Law('1·H = H', 'Putting something beside nothing leaves it as it was.',
                 lambda f, g, h, k: (times(ONE, h), h)),
        'X': Law('X·H = H with a point set by it', 'A single point beside a thing is the same as a point round it.',
                 lambda f, g, h, k: (times(X, h), tuple(n * a for n, a in enumerate((0,) + h[:-1])))),
        '·': Law('(F·G)·H = F·(G·H)', 'Things side by side can be grouped in any order, and the whole is the same.',
                 lambda f, g, h, k: (times(times(f, g), h), times(f, times(g, h)))),
        '+': Law('(F+G)·H = F·H + G·H', 'A choice beside a thing is a choice of two pairs that share it.',
                 lambda f, g, h, k: (times(plus(f, g), h), plus(times(f, h), times(g, h)))),
        '′': Law('F′·H + F·H′ = (F·H)′', 'An open thing beside a closed one is one of the two ways the pair can be open.',
                 lambda f, g, h, k: (plus(times(opened(f), h), times(f, opened(h))), opened(times(f, h))), ORDER - 1),
        '∘': Law('F(G)·K(G) = (F·K)(G)', 'Two forms side by side, filled alike, are one larger form filled that way.',
                 lambda f, g, h, k: (times(put_in(f, g), put_in(k, g)), put_in(times(f, k), g))),
        'μ': Law('A·H = X·F(A)·H', 'A grown thing beside another keeps its outer point round its own contents only.',
                 lambda f, g, h, k: (times(grown(f), h), times(times(X, h), put_in(f, grown(f))))),
    },
    '+': {
        '1': Law('1 + H', 'Either nothing, or a thing.',
                 lambda f, g, h, k: (plus(ONE, h), (h[0] + 1,) + h[1:])),
        'X': Law('X + H', 'Either a single point, or a thing.',
                 lambda f, g, h, k: (plus(X, h), (h[0], h[1] + 1) + h[2:])),
        '·': Law('F·G + F·K = F·(G+K)', 'A choice between two pairs that share a part is that part beside a choice.',
                 lambda f, g, h, k: (plus(times(f, g), times(f, k)), times(f, plus(g, k)))),
        '+': Law('(F+G)+H = H+(G+F)', 'Alternatives can be taken in any order and each stands for the others equally.',
                 lambda f, g, h, k: (plus(plus(f, g), h), plus(h, plus(g, f)))),
        '′': Law('F′ + K′ = (F+K)′', 'A choice of two open things is one choice that is open.',
                 lambda f, g, h, k: (plus(opened(f), opened(k)), opened(plus(f, k)))),
        '∘': Law('F(G) + K(G) = (F+K)(G)', 'A choice of two forms filled alike is a chosen form, then filled.',
                 lambda f, g, h, k: (plus(put_in(f, g), put_in(k, g)), put_in(plus(f, k), g))),
        'μ': Law('A + H = X·F(A) + H', 'Either go on growing by the rule, or take something else.',
                 lambda f, g, h, k: (plus(grown(f), h), plus(h, times(X, put_in(f, grown(f)))))),
    },
    '′': {
        '1': Law('1′ = 0', 'Nothing has no place that could be opened.',
                 lambda f, g, h, k: (opened(ONE), ZERO)),
        'X': Law('X′ = 1', 'Opening the only point there is leaves nothing.',
                 lambda f, g, h, k: (opened(X), ONE)),
        '·': Law('(F·G)′ = F′·G + F·G′', 'When a pair opens, one part opens while the other holds, or the reverse.',
                 lambda f, g, h, k: (opened(times(f, g)), plus(times(opened(f), g), times(f, opened(g)))), ORDER - 1),
        '+': Law('(F+G)′ = F′ + G′', 'When a choice opens, each alternative opens by itself.',
                 lambda f, g, h, k: (opened(plus(f, g)), plus(opened(f), opened(g)))),
        '′': Law('F″ = F with two open places', 'Opening an open thing gives a first open place and a second.',
                 lambda f, g, h, k: (opened(opened(f)), f[2:] + (0, 0))),
        '∘': Law('F(G)′ = F′(G)·G′', 'When a filled form opens, it opens in one of the fillings and in the outer form there, together.',
                 lambda f, g, h, k: (opened(put_in(f, g)), times(put_in(opened(f), g), opened(g))), ORDER - 1),
        'μ': Law('A′ = F(A)·(1 + P + P² + …), P = X·F′(A)', 'Where a grown thing can grow next, there is a path from its outermost point to that place.',
                 lambda f, g, h, k: (opened(grown(f)), times(put_in(f, grown(f)), _path(times(X, put_in(opened(f), grown(f)))))), ORDER - 1),
    },
    '∘': {
        '1': Law('1(H) = 1', 'Filling nothing changes nothing.',
                 lambda f, g, h, k: (put_in(ONE, h), ONE)),
        'X': Law('X(H) = H', 'A whole put in the place of a single point is that whole.',
                 lambda f, g, h, k: (put_in(X, h), h)),
        '·': Law('(F·G)(H) = F(H)·G(H)', 'Filling a pair fills both parts in the same way.',
                 lambda f, g, h, k: (put_in(times(f, g), h), times(put_in(f, h), put_in(g, h)))),
        '+': Law('(F+G)(H) = F(H) + G(H)', 'Filling a choice fills whichever is chosen.',
                 lambda f, g, h, k: (put_in(plus(f, g), h), plus(put_in(f, h), put_in(g, h)))),
        '′': Law('F′(H)·H′ = F(H)′', 'An open form can be filled everywhere but at its open place.',
                 lambda f, g, h, k: (times(put_in(opened(f), h), opened(h)), opened(put_in(f, h))), ORDER - 1),
        '∘': Law('F(G)(H) = F(G(H))', 'Fill within fill: whichever is done first, the result is the same whole.',
                 lambda f, g, h, k: (put_in(put_in(f, g), h), put_in(f, put_in(g, h)))),
        'μ': Law('A(H) = B, where B = H·F(B)', 'Filling every point of a grown thing is the same as growing with the filling from the start.',
                 lambda f, g, h, k: (put_in(grown(f), h), _solve(lambda b: times(h, put_in(f, b))))),
    },
    'μ': {
        '1': Law('B = X·1 = X', 'A rule that puts nothing inside stops after one point.',
                 lambda f, g, h, k: (grown(ONE), X)),
        'X': Law('B = X·B, so B = 0', 'A rule that must put exactly one more inside never ends, so it finishes nothing.',
                 lambda f, g, h, k: (grown(X), ZERO)),
        '·': Law('B = X·F(B)·G(B)', 'Every point holds two groups side by side, each grown by the whole rule.',
                 lambda f, g, h, k: (grown(times(f, g)), _solve(lambda b: times(times(X, put_in(f, b)), put_in(g, b))))),
        '+': Law('B = X·F(B) + X·G(B)', 'At every point the rule chooses again between two ways to go on.',
                 lambda f, g, h, k: (grown(plus(f, g)), _solve(lambda b: plus(times(X, put_in(f, b)), times(X, put_in(g, b)))))),
        '′': Law('B = X·F′(B)', 'Every point holds an arrangement with one place left open, taken by the point itself.',
                 lambda f, g, h, k: (grown(opened(f[:-1] + (0,))), _solve(lambda b: times(X, put_in(opened(f), b)))), ORDER - 1),
        '∘': Law('B = X·F(C), C = G(B)', 'Two rules take turns: each level of one turns into a level of the other.',
                 lambda f, g, h, k: (grown(put_in(f, g)), times(X, put_in(f, _solve(lambda c: put_in(g, times(X, put_in(f, c)))))))),
        'μ': Law('B = X·A(B), so B = 0', 'A rule that is itself always growing has no first step, so it repeats without ever starting.',
                 lambda f, g, h, k: (grown(grown(f)), ZERO)),
    },
}


def holds(column: str, row: str, f: Counts, g: Counts, h: Counts, k: Counts) -> bool:
    """Whether both sides of a law count the same. G and H must have nothing on no points."""
    law = LAWS[column][row]
    left, right = law.sides(f, g, h, k)
    return left[:law.exact] == right[:law.exact]


if __name__ == '__main__':
    for column in OPERATIONS:
        print(f'{column}  {MEANING[column]}')
        for row in OPERATIONS:
            print(f'    {row}  {LAWS[column][row].formula:42} {LAWS[column][row].words}')
