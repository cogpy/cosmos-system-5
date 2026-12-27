# The 36 sequences of A Pattern Language as terms

Christopher Alexander's 253 patterns run from regions down to ornaments, in 36 groups he calls sequences. Each pattern opens by naming larger patterns that it helps to complete and closes by naming smaller ones that complete it. Put every pattern inside the one it helps to complete and each sequence becomes a nesting of centres, so a sequence of n patterns is a term of System n.

![The 36 sequences drawn as nested circles](figures/apl-sequences.svg)

A pattern's number is written just before the bracket that closes it. `(((11)10)(9)8)` is pattern 8 holding 9 and 10, with 11 inside 10.

## What is settled and what is chosen

There are 1,617 links from a pattern to a larger one, about six for each. So a pattern can often be put in several places, and something has to choose. Here it goes inside the **nearest** larger pattern in its sequence, the one closest before it in Alexander's order.

- **The exact nesting is usually a choice.** Only 5 of the 36 sequences come out the same whichever way their links are followed. Taking the nearest pattern favours deep nestings, and taking the largest favours shallow ones.
- **Closed or not is never a choice.** What decides it is how many patterns have nothing larger in their own sequence, and that is a fact about the links. One such top makes the term closed: a single pattern that all the others help to complete, directly or through one another. 17 sequences are closed. Sequence 1 has only one pattern, which counts as open.
- **Open or bridge is settled for all but four.** With several tops the term is open if one of them stands alone and a bridge if they all hold something. In sequences 8, 18, 25 and 36 that depends on the choice.

## Is it more than chance?

Cut the same 253 patterns into runs of the same 36 lengths, in random order, 20,000 times, and compare:

| | Alexander's sequences | Average cut | Best cut |
|---|---:|---:|---:|
| Links kept inside a sequence | 307 | 236 | 283 |
| Closed sequences | 17 | 6 | 13 |

No random cut reached either number. The sequences are real units of the language: they keep their links to themselves, and they tend to gather under one pattern.

## The table

"Nestings" is how many different terms the links allow, out of all the ways to follow them.

### Towns

| | Sequence | Patterns | Kind | Tops | Term | Nestings |
|---:|---|---|---|---|---|---:|
| 1 | Regions instead of countries | 1 | open | Independent regions (1) | `(1)` | 1 of 1 |
| 2 | Regional policies | 2–7 | closed | The distribution of towns (2) | `(((4)(5)3)((7)6)2)` | 7 of 10 |
| 3 | Major structures which define the city | 8–11 | closed | Mosaic of subcultures (8) | `(((11)10)(9)8)` | 2 of 2 |
| 4 | Communities and neighborhoods | 12–15 | closed | Community of 7000 (12) | `(((15)14)(13)12)` | 2 of 3 |
| 5 | Community networks | 16–20 | open | Web of public transportation (16), Network of learning (18), Web of shopping (19) | `((17)(20)16)(18)(19)` | 1 of 1 |
| 6 | Character of local environments | 21–27 | open | Four-story limit (21), Nine per cent parking (22), Parallel roads (23), Sacred sites (24), Life cycle (26) | `((25)24)((27)26)(21)(22)(23)` | 1 of 1 |
| 7 | Local centers | 28–34 | open | Eccentric nucleus (28), Interchange (34) | `(((((32)(33)31)30)29)28)(34)` | 13 of 24 |
| 8 | Housing | 35–40 | bridge | Household mix (35), Degrees of publicness (36) | `(((38)(39)37)36)((40)35)` | 5 of 8 |
| 9 | Work | 41–48 | open | Work community (41), University as marketplace (43), Local town hall (44), Market of many shops (46), Health center (47) | `((42)41)((45)44)((48)47)(43)(46)` | 2 of 6 |
| 10 | Local road and path network | 49–57 | open | Looped local roads (49), Main gateways (53) | `((((((55)54)((57)56)52)51)50)49)(53)` | 66 of 128 |
| 11 | Public open land | 58–66 | open | Carnival (58), Quiet backs (59), Birth places (65) | `(((62)(63)61)58)(((66)64)(60)59)(65)` | 2 of 4 |
| 12 | Local common land | 67–74 | closed | Common land (67) | `(((71)(73)(74)68)(69)(70)(72)67)` | 4 of 8 |
| 13 | Transformation of the family | 75–79 | closed | The family (75) | `((((79)78)77)(76)75)` | 5 of 12 |
| 14 | Transformation of work and learning | 80–86 | open | Self-governing workshops and offices (80), Shopfront schools (85), Children's home (86) | `(((82)81)((84)83)80)(85)(86)` | 2 of 2 |
| 15 | Transformation of local shops and gathering places | 87–94 | open | Individually owned shops (87), Street cafe (88), Corner grocery (89), Beer hall (90), Traveller's inn (91), Bus stop (92) | `((94)91)((93)92)(87)(88)(89)(90)` | 1 of 2 |

### Buildings

| | Sequence | Patterns | Kind | Tops | Term | Nestings |
|---:|---|---|---|---|---|---:|
| 16 | The overall arrangement of a group of buildings | 95–103 | closed | Building complex (95) | `((((((102)101)100)(99)(103)98)97)(96)95)` | 81 of 432 |
| 17 | The position of individual buildings | 104–109 | closed | Site repair (104) | `(((((108)(109)107)106)105)104)` | 13 of 24 |
| 18 | Entrances, gardens, courtyards, roofs and terraces | 110–118 | open | Main entrance (110), Half-hidden garden (111), Hierarchy of open space (114), Cascade of roofs (116) | `(((113)112)111)(((118)117)116)((115)114)(110)` | 10 of 24 |
| 19 | Paths and squares | 119–126 | closed | Arcades (119) | `((((((126)125)(124)123)(122)121)120)119)` | 27 of 48 |
| 20 | Gradients and connection of space | 127–135 | closed | Intimacy gradient (127) | `((((((((135)134)133)132)131)129)128)(130)127)` | 84 of 320 |
| 21 | The most important areas and rooms (in a house) | 136–145 | open | Couple's realm (136), Private terrace on the street (140), A room of one's own (141), Bulk storage (145) | `(((((144)143)138)((142)139)137)136)(140)(141)(145)` | 12 of 24 |
| 22 | The most important areas and rooms (in offices, workshops and public buildings) | 146–152 | closed | Flexible office space (146) | `((((151)(152)148)147)((150)149)146)` | 7 of 12 |
| 23 | Outbuildings and access to the street and gardens | 153–158 | closed | Rooms to rent (153) | `((((((158)157)156)155)154)153)` | 13 of 24 |
| 24 | Knit the inside of the building to the outside | 159–168 | closed | Light on two sides of every room (159) | `(((((168)167)166)((162)(163)161)((165)164)160)159)` | 15 of 48 |
| 25 | Arrange the gardens, and the places in the gardens | 169–178 | bridge | Terraced slope (169), Garden wall (173) | `(((((((178)177)(176)175)172)171)170)169)((174)173)` | 142 of 216 |
| 26 | Inside, attach necessary minor rooms and alcoves | 179–189 | open | Alcoves (179), The fire (181), Eating atmosphere (182), Cooking layout (184), Communal sleeping (186) | `((((189)188)187)186)(((185)183)(180)179)(181)(182)(184)` | 8 of 12 |
| 27 | Fine tune the shape and size of rooms and alcoves | 190–196 | open | Ceiling height variety (190), Staircase volume (195), Corner doors (196) | `((((194)193)(192)191)190)(195)(196)` | 2 of 2 |
| 28 | Give the walls some depth | 197–204 | closed | Thick walls (197) | `((((201)200)199)(198)(202)(203)(204)197)` | 3 of 4 |

### Construction

| | Sequence | Patterns | Kind | Tops | Term | Nestings |
|---:|---|---|---|---|---|---:|
| 29 | Let the structure grow directly from your plans and your conception of the buildings | 205–208 | closed | Structure follows social spaces (205) | `((((208)207)206)205)` | 4 of 6 |
| 30 | Work out the complete structural layout | 209–213 | closed | Roof layout (209) | `(((((213)212)211)210)209)` | 7 of 12 |
| 31 | Mark the column locations and erect the main frame | 214–220 | closed | Root foundation (214) | `(((((220)219)217)(218)216)(215)214)` | 3 of 3 |
| 32 | Fix the exact positions for openings and frame them | 221–225 | closed | Natural doors and windows (221) | `(((225)224)(222)(223)221)` | 2 of 4 |
| 33 | Put in the following subsidiary patterns | 226–232 | open | Column place (226), Stair vault (228), Duct space (229), Dormer windows (231), Roof caps (232) | `((227)226)((230)229)(228)(231)(232)` | 1 of 1 |
| 34 | Put in the surfaces and indoor details | 233–240 | open | Floor surface (233), Lapped outside walls (234), Soft inside walls (235), Windows which open wide (236), Solid doors with glass (237), Filtered light (238) | `(((240)239)238)(233)(234)(235)(236)(237)` | 2 of 9 |
| 35 | Build outdoor details | 241–248 | open | Seat spots (241), Canvas roofs (244), Climbing plants (246), Paving with cracks between the stones (247) | `((((245)243)242)241)((248)247)(244)(246)` | 7 of 8 |
| 36 | Complete the building | 249–253 | bridge | Ornament (249), Different chairs (251) | `((250)(253)249)((252)251)` | 2 of 2 |

## Terms with names in Campbell's Systems

Thirty-four sequences have 4 to 10 patterns, so their terms are among those of Systems 4 to 10. The Term column has the nearest-pattern term and the last has every term the links allow. From [System 7](SYSTEM7_TERMS.md) on a name says where each centre is and not what the term is about. Where the links allow more than 20 terms, only their number is given.

| | Sequence | Term | Name | All the links allow |
|---:|---|---|---|---|
| 2 | Regional policies | 6T4-2-1 | Organized Input, Drawing on Routines, Within the Body | 6T1-2-1, 6T3-3-1, 6T4-2-1, 6T4-3-1, 6T5-3-1, 6T6-3-1, 6T8-3-1 |
| 3 | Major structures which define the city | T8 | Balanced Response | T6, T8 |
| 4 | Communities and neighborhoods | T8 | Balanced Response | T6, T8 |
| 5 | Community networks | 5T4-3 | Organized Input, Shared Between Routine and Form | 5T4-3 |
| 6 | Character of local environments | 7T3-3-3-3 | Idea Transference, Facing Emotion, Facing Routines, Answered by Form | 7T3-3-3-3 |
| 7 | Local centers | 7T7-1-1-3 | Quantized Memory, Held in Emotion, Held in Routines, Answered by Form | 7T1-2-1-3, 7T3-1-1-3, 7T3-3-1-3, 7T4-1-1-3, 7T4-2-1-3, 7T4-3-1-3, 7T5-2-1-3, 7T5-3-1-3, 7T7-1-1-3, 7T7-3-1-3, 7T8-1-1-3, 7T8-3-1-3, 7T9-3-1-3 |
| 8 | Housing | 6T7-3-2 | Quantized Memory, Facing Routines, Routines Filled by Form | 6T4-1-3, 6T4-2-4, 6T6-3-2, 6T7-3-2, 6T8-3-2 |
| 9 | Work | 8T3-3-3-3-2 | Idea Transference, Facing the Senses, Facing Emotion, Facing Routines, Routines Filled by Form | 8T3-3-3-3-2, 8T4-3-3-3-2 |
| 10 | Local road and path network | 9T3-1-1-1-1-3 | Idea Transference, Held in Thought, Held in the Senses, Held in Emotion, Held in Routines, Answered by Form | 66 terms |
| 11 | Public open land | 9T8-3-2-2-4-3 | Balanced Response, Facing Thought, Drawing on the Senses, Drawing on Emotion, Emotion and Routines Side by Side, Answered by Form | 9T8-3-2-2-4-3, 9T8-3-2-4-2-3 |
| 12 | Local common land | 8T6-3-3-3-1 | Corporeal Body, Facing the Senses, Facing Emotion, Facing Routines, Within the Body | 8T1-3-3-2-1, 8T1-3-3-3-1, 8T4-3-3-3-1, 8T6-3-3-3-1 |
| 13 | Transformation of the family | 5T5-1 | Physical Action, Host Intention Fueled by Emotion | 5T1-1, 5T2-1, 5T3-1, 5T4-1, 5T5-1 |
| 14 | Transformation of work and learning | 7T3-1-3-3 | Idea Transference, Held in Emotion, Facing Routines, Answered by Form | 7T2-1-3-3, 7T3-1-3-3 |
| 15 | Transformation of local shops and gathering places | 8T3-3-3-3-3 | Idea Transference, Facing the Senses, Facing Emotion, Facing Routines, Answered by Form | 8T3-3-3-3-3 |
| 16 | The overall arrangement of a group of buildings | 9T5-3-1-1-3-1 | Physical Action, Facing Thought, Held in the Senses, Held in Emotion, Facing Routines, Within the Body | 81 terms |
| 17 | The position of individual buildings | 6T7-1-1 | Quantized Memory, Held in Routines, Within the Body | 6T1-2-1, 6T3-1-1, 6T3-3-1, 6T4-1-1, 6T4-2-1, 6T4-3-1, 6T5-2-1, 6T5-3-1, 6T7-1-1, 6T7-3-1, 6T8-1-1, 6T8-3-1, 6T9-3-1 |
| 18 | Entrances, gardens, courtyards, roofs and terraces | 9T5-2-2-3-3-2 | Physical Action, Drawing on Thought, Drawing on the Senses, Facing Emotion, Facing Routines, Routines Filled by Form | 9T2-1-3-3-3-2, 9T3-3-2-2-3-2, 9T3-3-2-4-2-3, 9T3-3-2-4-3-2, 9T3-3-2-4-4-3, 9T4-2-2-3-3-2, 9T4-2-4-3-3-2, 9T5-2-2-3-3-2, 9T8-3-2-2-3-3, 9T8-3-2-4-3-3 |
| 19 | Paths and squares | 8T8-3-1-1-1 | Balanced Response, Facing the Senses, Held in Emotion, Held in Routines, Within the Body | 27 terms |
| 20 | Gradients and connection of space | 9T9-1-1-1-3-1 | Universal Hierarchy, Held in Thought, Held in the Senses, Held in Emotion, Facing Routines, Within the Body | 84 terms |
| 21 | The most important areas and rooms (in a house) | 10T5-2-1-1-3-3-3 | Physical Action, Drawing on a Role, Held in Thought, Held in the Senses, Facing Emotion, Facing Routines, Answered by Form | 10T1-2-1-1-3-3-3, 10T2-1-3-1-3-3-3, 10T3-1-3-1-3-3-3, 10T3-3-1-1-3-3-3, 10T4-2-1-1-3-3-3, 10T4-2-2-1-3-3-3, 10T5-2-1-1-3-3-3, 10T5-2-2-1-3-3-3, 10T5-3-2-1-3-3-3, 10T5-3-3-1-3-3-3, 10T8-3-2-1-3-3-3, 10T8-3-3-1-3-3-3 |
| 22 | The most important areas and rooms (in offices, workshops and public buildings) | 7T7-3-2-1 | Quantized Memory, Facing Emotion, Drawing on Routines, Within the Body | 7T1-3-2-1, 7T3-3-2-1, 7T3-3-3-1, 7T4-3-2-1, 7T5-3-2-1, 7T7-3-2-1, 7T8-3-2-1 |
| 23 | Outbuildings and access to the street and gardens | 6T9-1-1 | Universal Hierarchy, Held in Routines, Within the Body | 6T1-2-1, 6T2-1-1, 6T3-1-1, 6T3-3-1, 6T4-2-1, 6T5-1-1, 6T5-2-1, 6T5-3-1, 6T7-1-1, 6T7-3-1, 6T8-3-1, 6T9-1-1, 6T9-3-1 |
| 24 | Knit the inside of the building to the outside | 10T4-2-2-3-2-1-1 | Organized Input, Drawing on a Role, Drawing on Thought, Facing the Senses, Drawing on Emotion, Held in Routines, Within the Body | 10T1-3-3-3-2-1-1, 10T2-1-3-3-2-1-1, 10T3-3-2-2-3-1-1, 10T3-3-2-4-2-1-1, 10T3-3-2-4-3-1-1, 10T3-3-2-4-4-1-1, 10T3-3-3-2-5-1-1, 10T3-3-3-3-2-1-1, 10T3-3-3-3-3-1-1, 10T4-2-2-3-2-1-1, 10T4-2-4-3-2-1-1, 10T4-3-3-3-2-1-1, 10T5-3-3-3-2-1-1, 10T6-3-3-3-2-1-1, 10T8-3-3-3-2-1-1 |
| 25 | Arrange the gardens, and the places in the gardens | 10T8-1-1-1-1-3-2 | Balanced Response, Held in a Role, Held in Thought, Held in the Senses, Held in Emotion, Facing Routines, Routines Filled by Form | 142 terms |
| 27 | Fine tune the shape and size of rooms and alcoves | 7T8-1-3-3 | Balanced Response, Held in Emotion, Facing Routines, Answered by Form | 7T5-1-3-3, 7T8-1-3-3 |
| 28 | Give the walls some depth | 8T5-3-3-3-1 | Physical Action, Facing the Senses, Facing Emotion, Facing Routines, Within the Body | 8T1-3-3-2-1, 8T1-3-3-3-1, 8T5-3-3-3-1 |
| 29 | Let the structure grow directly from your plans and your conception of the buildings | T9 | Universal Hierarchy | T6, T7, T8, T9 |
| 30 | Work out the complete structural layout | 5T9-1 | Primary Universal Term, Universal Hierarchy | 5T2-1, 5T3-1, 5T4-1, 5T5-1, 5T6-1, 5T8-1, 5T9-1 |
| 31 | Mark the column locations and erect the main frame | 7T5-1-3-1 | Physical Action, Held in Emotion, Facing Routines, Within the Body | 7T2-1-3-1, 7T4-2-2-1, 7T5-1-3-1 |
| 32 | Fix the exact positions for openings and frame them | 5T2-1 | Idea Creation from an Emotional Routine | 5T1-1, 5T2-1 |
| 33 | Put in the following subsidiary patterns | 7T3-3-3-3 | Idea Transference, Facing Emotion, Facing Routines, Answered by Form | 7T3-3-3-3 |
| 34 | Put in the surfaces and indoor details | 8T5-3-3-3-3 | Physical Action, Facing the Senses, Facing Emotion, Facing Routines, Answered by Form | 8T3-3-3-3-3, 8T5-3-3-3-3 |
| 35 | Build outdoor details | 8T9-3-3-3-2 | Universal Hierarchy, Facing the Senses, Facing Emotion, Facing Routines, Routines Filled by Form | 8T3-1-3-3-3, 8T4-1-3-3-3, 8T7-1-3-3-3, 8T7-3-3-3-2, 8T8-1-3-3-3, 8T8-3-3-3-2, 8T9-3-3-3-2 |
| 36 | Complete the building | 5T4-2 | Goal Transfer, Organized Input Drawing on Physical Resources | 5T4-2, 5T8-3 |

The match is one of shape. Patterns 205 to 208 can be read as Term 9 because each of them helps to complete the one before. That does not make them about what Campbell's Term 9 is about.

## The language as a whole

Followed across all 253, every pattern leads back to pattern 1, Independent Regions, with one exception. Pattern 18, Network of Learning, names nothing larger, and no earlier pattern names it: Alexander introduces it as another network, conceptual where transportation is physical. So the whole language has two tops, 1 and 18, whatever the choice.

Taking the nearest larger pattern puts 252 under pattern 1, itself included, and leaves 18 alone. Other choices give 18 some of the seven patterns that name it.

A pattern can also be read as the tree of everything below it. That cannot give each of the 253 a tree of its own: 96 of them hold nothing, so they would all be the same.

## In the AtomSpace

[`atomspace/apl_terms.scm`](../atomspace/apl_terms.scm) joins the sequences to their terms, using the names that `cogpy/cog253` gives to Alexander's patterns and sequences, so the two can be loaded together. It keeps apart what the links settle (`helps-complete`, `top-of`, `has-kind`) and what is only the nearest reading (`nearest-holder`, `nearest-term`). [`atomspace/apl.scm`](../atomspace/apl.scm) answers questions about them:

```scheme
(load "atomspace/apl.scm")
(sequences-of-kind "closed")    ; the 17 that must be closed
(tops-of 11)                    ; (58 59 65)
(term-of-sequence 29)           ; ("T9" "Universal Hierarchy")
(same-shape 3)                  ; (4)
(one-flip-from 28)              ; (34)
```

## Source

*A Pattern Language* (Christopher Alexander, Sara Ishikawa, Murray Silverstein and others, Oxford University Press, 1977). Only its numbers, titles, headings and links are used here, read from saved web pages by [`tools/apl_links.py`](../tools/apl_links.py).

- A link counts if either end states it. Under a third are stated at both.
- References that run against the order of the book, 277 of them, are left out.
- The pages have 24 misprinted numbers, such as SUBCULTURE BOUNDARY (3) for 13. The title was followed. Nine references had lost their link and were restored.
- The page of pattern 56 is missing. Its links come from another list, which does not say which patterns are larger, so the lower numbers were taken to be.
