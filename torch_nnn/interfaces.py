"""
What a term does, read off its nesting: Campbell's R and P, and the words for them.

    python3 -m torch_nnn.interfaces '((4)3)(1)(2)'

A term is written with each centre's number just before the bracket that closes it:
'((4)3)(1)(2)' is centre 4 inside 3, with 1 and 2 apart. Outside everything is D.
An innermost centre has nothing in it but L0, the light every centre shares.

The rule, from his definition of a relational whole ("energy efflux from L0 within one
or more centers completes a circuit back to L0 within another center"):

    Energy leaves L0 through an innermost centre and crosses outward, interface by
    interface. Where it comes out facing another centre it completes a circuit into
    that centre's L0: a relational whole, R. A closed term also lets it out to D on
    its own: a projection, P. One term can do both.

How interfaces face each other depends on how many share a space. Only pairs and triads face, as
many triads as there can be without leaving a centre alone:

    1   nothing to face; energy passes through, and one centre directs the next
    2   both innermost: coalesced as one. Otherwise: countercurrent R
    3   a triad, the only arrangement of mutually closed surfaces
    4   two pairs
    5   a triad and a coalesced pair
    6   two triads (from here on not his: the same rule carried on)
    7   two pairs and a triad
    8   a pair and two triads
    9   three triads

These are his own: "Only triadic relationships of this general kind are mutually closed",
the "coalesced pairs of centers in Term 1", and, for five, his drawing of all five apart.

One case needs more. In System 4's Term 3 the two outer walls partly coalesce, and R1 to
R4 begin or end between a wall and its content rather than at L0. He draws that and says
so, but gives no reason. Here it is taken to happen whenever both walls hold something,
which is an inference. It is then the one way two centres can face in which neither can go
into the other: see crossings.py.

Every labelled path in his System 3 and 4 figures comes out of this, except that R1 and
R2 of Term 3 carry no arrowheads to compare. Which loop is called R1 is his habit of
drawing, not part of the rule, and his sources differ on it. R3 of 5T1-2 and the virtual
images are not derived: they are fitted to the two drawings that have them.
"""

import sys
from dataclasses import dataclass
from typing import Dict, Iterator, List, NamedTuple, Optional, Sequence, Tuple


# --- terms ----------------------------------------------------------------------

@dataclass(frozen=True)
class Centre:
    n: int
    inside: Tuple['Centre', ...] = ()

    @property
    def height(self) -> int:
        """Interfaces from L0 up to and including this one."""
        return 1 + max((c.height for c in self.inside), default=0)


Term = Tuple[Centre, ...]


def parse(text: str) -> Term:
    stack: List[List[Centre]] = [[]]
    digits = ''
    for ch in text:
        if ch == '(':
            stack.append([])
        elif ch.isdigit():
            digits += ch
        elif ch == ')':
            inside = tuple(stack.pop())
            stack[-1].append(Centre(int(digits), inside))
            digits = ''
        elif not ch.isspace():
            raise ValueError(f'unexpected {ch!r} in {text!r}')
    if len(stack) != 1 or digits:
        raise ValueError(f'unbalanced: {text!r}')
    return tuple(stack[0])


def write(term: Term) -> str:
    """Centres that hold others first, then the rest in order."""
    return ''.join(f'({write(c.inside)}{c.n})' for c in sorted(term, key=lambda c: (-c.height, c.n)))


def centres(term: Term) -> Iterator[Centre]:
    for c in term:
        yield from centres(c.inside)
        yield c


def relabel(term: Term, names: Dict[int, int]) -> Term:
    return tuple(Centre(names.get(c.n, c.n), relabel(c.inside, names)) for c in term)


def regenerative(term: Term) -> Term:
    """In the regenerative mode centres 1 and 2 change places."""
    return relabel(term, {1: 2, 2: 1})


def matula(term: Term) -> int:
    from .matula import nth_prime
    m = 1
    for c in term:
        m *= nth_prime(matula(c.inside))
    return m


# --- arrangements ---------------------------------------------------------------

Path = Tuple[int, ...]


def exits(c: Centre) -> List[Path]:
    """The way out of c from each L0 inside it: the centres crossed, innermost first."""
    if not c.inside:
        return [(c.n,)]
    return [path + (c.n,) for inner in c.inside for path in exits(inner)]


def groups(members: Sequence[Centre]) -> List[Tuple[Centre, ...]]:
    """How the centres sharing one space face each other: pairs and triads."""
    m = sorted(members, key=lambda c: c.n)
    pairs = {0: 0, 1: 2, 2: 1}[len(m) % 3] if len(m) > 1 else 0
    return ([tuple(m[2 * i:2 * i + 2]) for i in range(pairs)]
            + [tuple(m[i:i + 3]) for i in range(2 * pairs, len(m), 3)])


class Facing(NamedTuple):
    owner: Optional[int]          # the centre whose inside this is; None for D
    kind: str                     # through, coalesced, facing, triad
    members: Tuple[Centre, ...]


def partly_coalesced(members: Sequence[Centre]) -> bool:
    """Whether two that face each other do so as in System 4's Term 3: each of them holds something."""
    return len(members) == 2 and all(c.inside for c in members)


def facings(term: Term, owner: Optional[int] = None) -> Iterator[Facing]:
    """Every space in the term, innermost first."""
    for c in term:
        if c.inside:
            yield from facings(c.inside, c.n)
    if len(term) == 1:
        yield Facing(owner, 'through', tuple(term))
        return
    for g in groups(term):
        if len(g) == 3:
            yield Facing(owner, 'triad', g)
        else:
            yield Facing(owner, 'coalesced' if all(not c.inside for c in g) else 'facing', g)


# --- relations ------------------------------------------------------------------

class Relation(NamedTuple):
    label: str        # R1, R2 ... P1, P2 ...
    path: Path        # the centres crossed, in order
    kind: str         # whole, identity, coalescence, transfer, bipolar, projection


class View(NamedTuple):
    """The virtual images that one coalesced pair gives."""
    kind: str                                # beside: beside two that face. within: within three. behind: behind one of three
    images: Tuple[Tuple[int, int], ...]
    at: Optional[int] = None                 # the interface the image stands at, if one does


class Analysis(NamedTuple):
    term: Term
    facings: Tuple[Facing, ...]
    relations: Tuple[Relation, ...]
    views: Tuple['View', ...]

    @property
    def images(self) -> Tuple[Tuple[int, int], ...]:
        """Pairs of centres with a virtual image between."""
        return tuple(pair for v in self.views for pair in v.images)

    @property
    def image_at(self) -> Tuple[int, ...]:
        """The interfaces that an image stands at."""
        return tuple(v.at for v in self.views if v.at)


def _receiver(ways: Sequence[Path], source: int, lead: int) -> Path:
    """
    Which L0 a circuit completes in when there is a choice: the Idea, centre 1, or
    centre 2 in the regenerative mode. What starts from the Idea completes in Form.
    """
    for way in ways:
        if way[0] == lead:
            return way
    return max(ways, key=lambda w: w[0]) if source == lead else min(ways, key=lambda w: w[0])


def _form_first(sources: Sequence[int], idea_first: bool = False) -> List[int]:
    """Campbell numbers from the Form side in, then from the Idea up. In System 3, from the Idea."""
    if idea_first:
        return sorted(sources)
    top = max(sources)
    return [top] + sorted(s for s in sources if s != top)


def analyse(term: Term, lead: int = 1) -> Analysis:
    """All relations of a term. lead is 1 in the expressive mode and 2 in the regenerative."""
    found = tuple(facings(term))
    idea_first = sum(1 for _ in centres(term)) < 4
    relations: List[Relation] = []
    views: List[View] = []
    across: Dict[Facing, Path] = {}                       # one circuit of each facing pair

    def add(path: Path, kind: str) -> None:
        count = sum(r.kind != 'identity' for r in relations)
        relations.append(Relation(f'R{count + 1}', path, kind))

    for f in found:
        ways = {c.n: exits(c) for c in f.members}
        if f.kind == 'facing':
            a, b = sorted(f.members, key=lambda c: -max(w[0] for w in ways[c.n]))  # a holds the Form side
            if partly_coalesced(f.members):
                # Neither wall is next to L0, so the walls coalesce as well as they can, and
                # each side passes its own content over to the other.
                add((a.n, b.n), 'coalescence')
                add((b.n, a.n), 'coalescence')
                for way in ways[a.n]:
                    add((b.n,) + tuple(reversed(way)), 'transfer')
                for way in ways[b.n]:
                    add((a.n,) + tuple(reversed(way)), 'transfer')
                order = list(reversed(_form_first([w[0] for c in f.members for w in ways[c.n]])))
            else:
                order = _form_first([w[0] for c in f.members for w in ways[c.n]], idea_first)
            side = {w[0]: (w, ways[b.n if c is a else a.n]) for c in f.members for w in ways[c.n]}
            for s in order:
                way, far = side[s]
                path = way + tuple(reversed(_receiver(far, s, lead)))
                across[f] = across.get(f) or path
                add(path, 'whole')
        elif f.kind == 'triad':
            for a in f.members:
                for b in f.members:
                    if a is not b:
                        relations.append(Relation(f'R{a.n},{b.n}', (a.n, b.n), 'identity'))
            holding = [c for c in f.members if c.inside]
            nested = [w for c in holding for w in ways[c.n]]
            if len(holding) > 1:
                # Rings that hold something answer each other, every two of them both ways.
                for s in _form_first([w[0] for w in nested]):
                    way = next(w for w in nested if w[0] == s)
                    for c in holding:
                        if c.n != way[-1]:
                            add(way + tuple(reversed(_receiver(ways[c.n], s, lead))), 'whole')
            elif len(nested) == 2 and nested[0][1:] == nested[1][1:]:
                # A coalesced pair behind one ring: each of the two goes on to one of the other rings.
                # In Term 1 he lines up 1 with 4, so 1 takes the lower number. R1 is on the Form side.
                pair = sorted(nested, key=lambda w: w[0] != lead)
                ends = sorted((w for c in f.members if not c.inside for w in ways[c.n]), key=lambda w: w[0])
                for way, end in reversed(list(zip(pair, ends))):
                    add(way + end, 'whole')
            elif nested:
                far = [w for c in f.members if not c.inside for w in ways[c.n]]
                for s in _form_first([w[0] for w in nested]):
                    add(next(w for w in nested if w[0] == s) + tuple(reversed(_receiver(far, s, lead))), 'whole')

    # A coalesced pair gives the centres it relates to a common inside and outside. From System 5
    # on what those centres share shows as a virtual image between them. Campbell drew two such
    # terms: five apart, where the pair relates from within each ring of a triad, and 5T1-2, where
    # it stands beside two centres with a wall between. He says there are three. The third here is
    # the one other term with both a triad and a pair, the pair being within one of the rings.
    for owner in dict.fromkeys(f.owner for f in found):
        here = {f.kind: f for f in found if f.owner == owner}
        triads = [f for f in found if f.owner == owner and f.kind == 'triad']
        if 'coalesced' in here and triads:
            a, b, c = (m.n for m in triads[0].members)      # what coalesces is within one triad, if there are two
            views.append(View('within', ((a, b), (a, c), (b, c))))
        elif 'coalesced' in here and 'facing' in here:
            near, far = sorted(here['facing'].members, key=lambda c: c.height)
            views.append(View('beside', ((exits(near)[0][0], exits(far)[0][0]),), None if near.inside else far.n))
            pair = here['coalesced'].members
            add(across[here['facing']] + tuple(c.n for c in reversed(pair)), 'bipolar')     # round through both pairs
        for f in triads if 'coalesced' not in here else ():
            ring = next((c for c in f.members if len(c.inside) == 2 and c.height == 2), None)
            if ring:
                views.append(View('behind', tuple((ring.n, c.n) for c in f.members if c is not ring)))

    if len(term) == 1:
        ways_out = [w for c in term for w in exits(c)]
        if len(ways_out) > 1:
            starts = [w[0] for w in ways_out]
            order = _form_first(starts) if any(r.kind == 'whole' for r in relations) else sorted(starts)
            for i, s in enumerate(order, 1):
                relations.append(Relation(f'P{i}', next(w for w in ways_out if w[0] == s), 'projection'))
    return Analysis(term, found, tuple(relations), tuple(views))


# --- words ----------------------------------------------------------------------

NAMES: Dict[int, Dict[int, str]] = {
    3: {1: 'Idea', 2: 'Routine', 3: 'Form'},
    4: {1: 'Idea', 2: 'Knowledge', 3: 'Routine', 4: 'Form'},
    5: {1: 'Host Idea', 2: 'Conscious Knowledge', 3: 'Emotional Knowledge', 4: 'Routines', 5: 'Behavioral Form'},
    # Conceptual and Somatic are not Campbell's. Emotional is, and keeps its place next to Routines, which it fuels.
    6: {1: 'Host Idea', 2: 'Conceptual Knowledge', 3: 'Somatic Knowledge', 4: 'Emotional Knowledge', 5: 'Routines',
        6: 'Behavioral Form'},
    # Nor are these. The new centre breaks out at 2 and pushes the others down. See docs/SYSTEM7_TERMS.md.
    7: {1: 'Host Idea', 2: 'Virtual Knowledge', 3: 'Conceptual Knowledge', 4: 'Somatic Knowledge', 5: 'Emotional Knowledge',
        6: 'Routines', 7: 'Behavioral Form'},
    # Virtual Knowledge divided in two. See docs/SYSTEM8_TERMS.md.
    8: {1: 'Host Idea', 2: 'Civic Knowledge', 3: 'Role Knowledge', 4: 'Conceptual Knowledge', 5: 'Somatic Knowledge',
        6: 'Emotional Knowledge', 7: 'Routines', 8: 'Behavioral Form'},
    # And in three. See docs/SYSTEM9_TERMS.md.
    9: {1: 'Host Idea', 2: 'Creative Knowledge', 3: 'Civic Knowledge', 4: 'Role Knowledge', 5: 'Conceptual Knowledge',
        6: 'Somatic Knowledge', 7: 'Emotional Knowledge', 8: 'Routines', 9: 'Behavioral Form'},
    # A third type of knowledge. See docs/SYSTEM10_TERMS.md.
    10: {1: 'Host Idea', 2: 'Archetypal Knowledge', 3: 'Creative Knowledge', 4: 'Civic Knowledge', 5: 'Role Knowledge',
         6: 'Conceptual Knowledge', 7: 'Somatic Knowledge', 8: 'Emotional Knowledge', 9: 'Routines', 10: 'Behavioral Form'},
}

# What a centre is where a circuit starts, where it passes through, and where it completes.
ROLES: Dict[str, Tuple[str, str, str]] = {
    'Idea': ('the idea', 'the idea', 'becomes an idea'),
    'Host Idea': ('the Host person', "the Host's idea", "becomes the Host's idea"),
    'Knowledge': ('what is known', 'what is known', 'registers in what is known'),
    'Archetypal Knowledge': ('what every case is a case of', 'the archetype', 'joins the archetype'),
    'Creative Knowledge': ('what is being made', 'the making', 'enters into the making'),
    'Civic Knowledge': ('the shared world', 'the shared world', 'becomes part of the shared world'),
    'Role Knowledge': ('the part one would play', "one's part", "becomes one's part"),
    'Virtual Knowledge': ('what is willed', 'the will', 'becomes what is willed'),
    'Conscious Knowledge': ('what is consciously known', 'conscious knowledge', 'registers in conscious knowledge'),
    'Conceptual Knowledge': ('what is conceived', 'concepts', 'registers in conceptual knowledge'),
    'Emotional Knowledge': ('felt need', 'emotion', 'is emotionally known'),
    'Somatic Knowledge': ('what the body senses', 'the sense of the body', 'is bodily sensed'),
    'Routine': ('the routine', 'the routine', 'is directed to a routine'),
    'Routines': ('the patterned routine', 'routines', 'is directed to a routine'),
    'Form': ('the form of the environment', 'form', 'is directed toward form'),
    'Behavioral Form': ("the body's physical capacity", "the body's form", 'is directed toward behaviour'),
}
ACTS = {'is directed toward form': 'takes form', 'is directed toward behaviour': 'takes form in behaviour'}
UNIVERSAL = (3, 6, 9)      # Terms he gives no regenerative mode


class Words:
    """
    lead is 1 in the expressive mode and 2 in the regenerative. function is the System 4 term
    this is a form of: only Term 5, physical action, completes the act; elsewhere it is an urge.
    """

    def __init__(self, term: Term, lead: int = 1, function: int = 0):
        self.a = analyse(term, lead)
        self.names = NAMES[sum(1 for _ in centres(term))]
        self.lead, self.function = lead, function

    def name(self, n: int) -> str:
        return f'{self.names[n]}({n})'

    def _list(self, items: Sequence[str]) -> str:
        return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]

    def member(self, c: Centre) -> str:
        """A centre with what is in it: 'Routines(4), holding Behavioral Form(5)'."""
        if not c.inside:
            return self.name(c.n)
        return f'{self.name(c.n)} (holding {self._list([self.member(i) for i in c.inside])})'

    def arrangement(self) -> List[str]:
        """How the centres face each other, innermost space first."""
        lines = []
        where = {f.owner for f in self.a.facings if f.kind != 'through'}
        for f in self.a.facings:
            within = f'Within {self.name(f.owner)}, ' if f.owner else ''
            m = [self.member(c) for c in f.members]
            if f.kind == 'coalesced':
                line = f'{m[0]} is coalesced with {m[1]}, so the two share one inside and one outside'
            elif partly_coalesced(f.members):
                line = f'{m[0]} faces {m[1]}, and the two are partly coalesced'
            elif f.kind == 'facing':
                line = f'{m[0]} faces {m[1]}'
            elif f.kind == 'triad':
                line = f'{self._list(m)} are mutually closed, and linked in pairs both ways'
            else:
                continue
            lines.append(within + line + '.')
        for owner in dict.fromkeys(f.owner for f in self.a.facings):
            pairs = [f.members for f in self.a.facings if f.kind == 'coalesced' and f.owner == owner]
            if len(pairs) != 2:
                continue
            # Campbell sets the pairs one above the other across the Perceptual Axis.
            (one, two), (low, high) = pairs
            mine, other = (two, one) if self.lead == 1 else (one, two)
            lines.append(f'{self.name(mine.n)} lines up with {self.name(low.n)} on the subjective side of the '
                         f'Perceptual Axis, and {self.name(other.n)} with {self.name(high.n)} on the objective side.')
        chain = []
        inner = self.a.term
        while len(inner) == 1:
            chain.append(inner[0].n)
            inner = inner[0].inside
        if not inner:
            directs = [self.name(n) for n in reversed(chain)]
            lines.append(f'{directs[0]} directs ' + ', which directs '.join(directs[1:]) + '.')
        elif chain:
            around = [self.name(n) for n in reversed(chain) if n not in where]
            if around:
                lines.append('All of this is within ' + ', within '.join(around) + '.')
        return lines

    def relation(self, r: Relation) -> str:
        first, *rest = r.path
        start = ROLES[self.names[first]][0]
        if r.kind == 'coalescence':
            return f'{self.name(first)} and {self.name(rest[0])} balance each other where they join. No direction is drawn'
        if r.kind == 'bipolar':
            pair = self._list([self.name(n) for n in sorted(r.path[-2:])])
            return (f'{pair}, coalesced as one, share the inside and outside of {self.name(first)} and '
                    f'{self.name(r.path[-3])}, and so join those two across {self._list([self.name(n) for n in r.path[1:-3]])}')
        if r.kind == 'transfer':
            return f'{self.name(first)} assimilates {self.name(rest[-1])} by way of {self.name(rest[0])}'
        crossed = rest if r.kind == 'projection' else rest[:-1]
        end = 'projects outward on its own' if r.kind == 'projection' else ROLES[self.names[rest[-1]]][2]
        if self.function == 5:
            end = ACTS.get(end, end)
        via = ', through ' + ', then '.join(ROLES[self.names[n]][1] for n in crossed) + ',' if crossed else ''
        return f'{start}{via} {end}'

    def round_a_pair(self) -> List[Facing]:
        """The triads that have what coalesces within them, and so an image between each two rings."""
        within = {v.images[0] for v in self.a.views if v.kind == 'within'}
        return [f for f in self.a.facings if f.kind == 'triad' and (f.members[0].n, f.members[1].n) in within]

    def relations(self) -> List[Tuple[str, str, str]]:
        """(label, path, sentence) for every numbered relation."""
        out = []
        labelled = {c.n for f in self.round_a_pair() for c in f.members}
        for r in self.a.relations:
            if r.kind == 'identity' and r.path[0] not in labelled:    # he labels these only in 5T1-3
                continue
            both = ' <-> ' if r.kind in ('bipolar', 'coalescence') else ' -> '
            path = both.join(map(str, r.path)) + (' -> D' if r.kind == 'projection' else '')
            if r.kind == 'coalescence' and out and out[-1][1] == both.join(map(str, r.path[::-1])):
                out[-1] = (f'{out[-1][0]}, {r.label}', *out[-1][1:])
                continue
            out.append((r.label, path, self.relation(r)))
        return out

    def notes(self) -> List[str]:
        lines = []
        inner = [f for f in self.a.facings if f.kind == 'coalesced']
        triads = [f for f in self.a.facings if f.kind == 'triad']
        for t in self.round_a_pair():
            pairs = [' and '.join(self.name(c.n) for c in f.members) + ', as one,' for f in inner if f.owner == t.owner]
            closed = 'the three closed centres' if len(triads) == 1 else self._list([self.name(c.n) for c in t.members])
            lines.append(f"{' and '.join(pairs)} relate from within each of {closed}.")
        for v in self.a.views:
            a, b = v.images[0]
            if v.kind == 'beside':
                lines.append(f"A virtual image stands between {self.name(a)} and {self.name(b)}{f', beside {self.name(v.at)}' if v.at else ''}.")
            elif v.kind == 'behind':
                lines.append(f'A virtual image may stand between {self.name(a)}, which holds the pair, and {self.name(b)} with {self.name(v.images[1][1])}.')
            else:
                lines.append(f"A virtual image stands between each two of them: {'; '.join(f'{self.name(x)} and {self.name(y)}' for x, y in v.images)}.")
        if self.function in UNIVERSAL:
            return lines
        ends = [r.label for r in self.a.relations if r.kind == 'whole' and r.path[-1] == self.lead]
        extra = f', so {self._list(ends)} complete{"s" if len(ends) == 1 else ""} in {self.name(3 - self.lead)} instead' if ends else ''
        mode = 'regenerative' if self.lead == 1 else 'expressive'
        lines.append(f'In the {mode} mode (1) and (2) change places{extra}.')
        return lines


def main() -> None:
    for text in sys.argv[1:] or ['((4)3)(1)(2)']:
        w = Words(parse(text))
        print(write(w.a.term))
        for line in w.arrangement() + [f'{l}  {p}: {t}' for l, p, t in w.relations()] + w.notes():
            print('  ' + line)


if __name__ == '__main__':
    main()
