"""
The names of the terms of Systems 6 to 10, which Campbell did not name.

A code says where each centre from (5) on is put. A name says the same in words, so no two terms of
a System have the same one. Until Systems 1 to 10 were drawn together (see polygraph) every step was
said on its own, and a System 10 name had seven parts:

    Quantized Memory, Held in a Role, Held in Thought, Held in the Senses, Held in Emotion,
    Facing Routines, Routines Filled by Form

Grouped by partition it is plain that this is one circle of eight beside one of two. So a run of one
step is now said once, and a centre is said together with what it is round:

    Quantized Memory, Held from a Role to Emotion, Facing Routines Round Form
"""

from typing import List, Sequence, Tuple

from .interfaces import NAMES, Term, centres

# What the centres are called inside a name, and with the article where one is needed.
SHORT = {'Host Idea': 'Idea', 'Archetypal Knowledge': 'Archetype', 'Creative Knowledge': 'Making', 'Civic Knowledge': 'World', 'Role Knowledge': 'Role',
         'Virtual Knowledge': 'Will', 'Conceptual Knowledge': 'Thought', 'Somatic Knowledge': 'Senses', 'Emotional Knowledge': 'Emotion',
         'Routines': 'Routines', 'Behavioral Form': 'Form'}
ARTICLE = {'Senses': 'the Senses', 'Role': 'a Role'}


def _row(words: Sequence[str]) -> str:
    """Centres that follow on from one another and are all put the same way."""
    return ' and '.join(words) if len(words) < 3 else f'from {words[0]} to {words[-1]}'


def _nested(steps: Sequence[Tuple[int, str]]) -> str:
    """Each 2 goes inside the centre before it, one circle further in. Each 4 goes beside it."""
    levels: List[List[str]] = []
    for where, word in steps:
        if levels and where == 4:
            levels[-1].append(word)
        else:
            levels.append([word])
    return ' Round '.join(' and '.join(level) for level in levels)


def full_name(code: str, family: str, term: Term) -> str:
    """
    The System 4 term a code begins with, then what is done with the centres from (5) on.

        1 1 1     Held from a Role to the Senses         each goes round all there is so far
        3 3       Facing Thought and the Senses          each stands apart
        3 2 4     Facing Emotion Round Routines and Form
        2 2       Drawing on a Role Round Thought        the first goes inside the centre before it
    """
    system = int(code.split('T')[0])
    short = {n: SHORT[name] for n, name in NAMES[system].items()}
    the = {n: ARTICLE.get(word, word) for n, word in short.items()}
    steps = list(zip(map(int, code.split('-')[1:]), range(5, system + 1)))
    out = [family]

    def more(*places: int) -> List[Tuple[int, int]]:
        """The steps that come next, for as long as they are of these kinds."""
        found = []
        while steps and steps[0][0] in places:
            found.append(steps.pop(0))
        return found
    while steps:
        where, n = steps.pop(0)
        if where == 1:
            run = [n] + [c for _, c in more(1)]
            words = ['the Body' if c == system else the[c] for c in run]
            out.append('Within the Body' if run == [system] else f"Held {'in ' if len(run) < 3 else ''}{_row(words)}")
        elif where == 2:
            out.append(f'Drawing on {_nested([(k, the[c]) for k, c in [(where, n)] + more(2, 4)])}')
        elif where == 3 and n == system:
            out.append('Answered by Form')
        elif where == 3:
            apart = [[(where, n)] + more(2, 4)]
            while steps and steps[0][0] == 3:
                apart.append([steps.pop(0)] + more(2, 4))
            plain = next((i for i, one in enumerate(apart) if len(one) > 1), len(apart))
            said = [('All ' if plain > 2 else '') + _row([the[one[0][1]] for one in apart[:plain]])] if plain else []
            out.append('Facing ' + ', and '.join(said + [_nested([(k, the[c]) for k, c in one]) for one in apart[plain:]]))
        else:
            holder = next(c for c in centres(term) if any(x.n == n for x in c.inside))
            beside = min((x.n for x in holder.inside if x.n != n), default=0)
            out.append(f'{short[holder.n]} Round {the[n]}' if where in (5, 7) else f'{short[beside]} and {short[n]} Side by Side')
    return ', '.join(out)
