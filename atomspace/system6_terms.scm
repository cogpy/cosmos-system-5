;;; The terms of Campbell's System 6: rooted trees with 7 nodes, so "system-order-7".
;;; Written by python3 -m torch_nnn.atomese 6. 533 atoms.
(use-modules (opencog))

(InheritanceLink (ConceptNode "system-order-7") (ConceptNode "A000081-system-strata"))
(MemberLink (ConceptNode "system-order-7") (ConceptNode "structural-self"))
(InheritanceLink (ConceptNode "nestor:6") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:6") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:6") (NumberNode 6) (NumberNode 1) (NumberNode 6) (NumberNode 5) (NumberNode 0)))
(InheritanceLink (ConceptNode "nestor:5-1") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:5-1") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:5-1") (NumberNode 6) (NumberNode 2) (NumberNode 5) (NumberNode 4) (NumberNode 1)))
(InheritanceLink (ConceptNode "nestor:4-2") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:4-2") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:4-2") (NumberNode 6) (NumberNode 2) (NumberNode 4) (NumberNode 4) (NumberNode 1)))
(InheritanceLink (ConceptNode "nestor:4-1-1") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:4-1-1") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:4-1-1") (NumberNode 6) (NumberNode 3) (NumberNode 4) (NumberNode 3) (NumberNode 2)))
(InheritanceLink (ConceptNode "nestor:3-3") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:3-3") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:3-3") (NumberNode 6) (NumberNode 2) (NumberNode 3) (NumberNode 4) (NumberNode 1)))
(InheritanceLink (ConceptNode "nestor:3-2-1") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:3-2-1") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:3-2-1") (NumberNode 6) (NumberNode 3) (NumberNode 3) (NumberNode 3) (NumberNode 2)))
(InheritanceLink (ConceptNode "nestor:3-1-1-1") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:3-1-1-1") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:3-1-1-1") (NumberNode 6) (NumberNode 4) (NumberNode 3) (NumberNode 2) (NumberNode 3)))
(InheritanceLink (ConceptNode "nestor:2-2-2") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:2-2-2") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:2-2-2") (NumberNode 6) (NumberNode 3) (NumberNode 2) (NumberNode 3) (NumberNode 2)))
(InheritanceLink (ConceptNode "nestor:2-2-1-1") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:2-2-1-1") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:2-2-1-1") (NumberNode 6) (NumberNode 4) (NumberNode 2) (NumberNode 2) (NumberNode 3)))
(InheritanceLink (ConceptNode "nestor:2-1-1-1-1") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:2-1-1-1-1") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:2-1-1-1-1") (NumberNode 6) (NumberNode 5) (NumberNode 2) (NumberNode 1) (NumberNode 4)))
(InheritanceLink (ConceptNode "nestor:1-1-1-1-1-1") (ConceptNode "nestor-dag-mass-6"))
(MemberLink (ConceptNode "nestor:1-1-1-1-1-1") (ConceptNode "system-order-7"))
(EvaluationLink
  (PredicateNode "nestor-dim-signature")
  (ListLink (ConceptNode "nestor:1-1-1-1-1-1") (NumberNode 6) (NumberNode 6) (NumberNode 1) (NumberNode 0) (NumberNode 5)))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:2-1-1-1-1") (ConceptNode "nestor:1-1-1-1-1-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:2-2-1-1") (ConceptNode "nestor:2-1-1-1-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:2-2-2") (ConceptNode "nestor:2-2-1-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:3-1-1-1") (ConceptNode "nestor:2-1-1-1-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:3-2-1") (ConceptNode "nestor:2-2-1-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:3-2-1") (ConceptNode "nestor:3-1-1-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:3-3") (ConceptNode "nestor:3-2-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:4-1-1") (ConceptNode "nestor:2-2-1-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:4-1-1") (ConceptNode "nestor:3-1-1-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:4-2") (ConceptNode "nestor:2-2-2")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:4-2") (ConceptNode "nestor:3-2-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:4-2") (ConceptNode "nestor:4-1-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:5-1") (ConceptNode "nestor:3-2-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:5-1") (ConceptNode "nestor:4-1-1")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:6") (ConceptNode "nestor:3-3")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:6") (ConceptNode "nestor:4-2")))
(EvaluationLink
  (PredicateNode "nestor-split-refines")
  (ListLink (ConceptNode "nestor:6") (ConceptNode "nestor:5-1")))
(InheritanceLink (ConceptNode "free-tree:n7:minM25") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM25") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:25") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:25") (NumberNode 25)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:25") (ConceptNode "(((()))((())))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:25") (ConceptNode "nestor:3-3")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:25") (ConceptNode "free-tree:n7:minM25")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:25") (NumberNode 0) (NumberNode 0) (NumberNode 2)))
(InheritanceLink (ConceptNode "free-tree:n7:minM27") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM27") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:27") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:27") (NumberNode 27)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:27") (ConceptNode "((())(())(()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:27") (ConceptNode "nestor:2-2-2")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:27") (ConceptNode "free-tree:n7:minM27")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:27") (NumberNode 0) (NumberNode 3)))
(InheritanceLink (ConceptNode "free-tree:n7:minM30") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM30") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:30") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:30") (NumberNode 30)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:30") (ConceptNode "(((()))(())())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:30") (ConceptNode "nestor:3-2-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:30") (ConceptNode "free-tree:n7:minM30")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:30") (NumberNode 1) (NumberNode 1) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:33") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:33") (NumberNode 33)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:33") (ConceptNode "((((())))(()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:33") (ConceptNode "nestor:4-2")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:33") (ConceptNode "free-tree:n7:minM25")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:33") (NumberNode 0) (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "free-tree:n7:minM35") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM35") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:35") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:35") (NumberNode 35)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:35") (ConceptNode "(((()))(()()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:35") (ConceptNode "nestor:3-3")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:35") (ConceptNode "free-tree:n7:minM35")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:35") (NumberNode 0) (NumberNode 0) (NumberNode 1) (NumberNode 1)))
(InheritanceLink (ConceptNode "free-tree:n7:minM36") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM36") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:36") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:36") (NumberNode 36)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:36") (ConceptNode "((())(())()())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:36") (ConceptNode "nestor:2-2-1-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:36") (ConceptNode "free-tree:n7:minM36")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:36") (NumberNode 2) (NumberNode 2)))
(InheritanceLink (ConceptNode "matula:39") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:39") (NumberNode 39)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:39") (ConceptNode "(((())())(()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:39") (ConceptNode "nestor:4-2")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:39") (ConceptNode "free-tree:n7:minM30")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:39") (NumberNode 0) (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "free-tree:n7:minM40") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM40") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:40") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:40") (NumberNode 40)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:40") (ConceptNode "(((()))()()())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:40") (ConceptNode "nestor:3-1-1-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:40") (ConceptNode "free-tree:n7:minM40")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:40") (NumberNode 3) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "free-tree:n7:minM42") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM42") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:42") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:42") (NumberNode 42)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:42") (ConceptNode "((()())(())())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:42") (ConceptNode "nestor:3-2-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:42") (ConceptNode "free-tree:n7:minM42")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:42") (NumberNode 1) (NumberNode 1) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:44") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:44") (NumberNode 44)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:44") (ConceptNode "((((())))()())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:44") (ConceptNode "nestor:4-1-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:44") (ConceptNode "free-tree:n7:minM35")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:44") (NumberNode 2) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:46") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:46") (NumberNode 46)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:46") (ConceptNode "(((())(()))())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:46") (ConceptNode "nestor:5-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:46") (ConceptNode "free-tree:n7:minM27")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:46") (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:47") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:47") (NumberNode 47)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:47") (ConceptNode "((((()))(())))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:47") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:47") (ConceptNode "free-tree:n7:minM30")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:47") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "free-tree:n7:minM48") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM48") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:48") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:48") (NumberNode 48)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:48") (ConceptNode "((())()()()())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:48") (ConceptNode "nestor:2-1-1-1-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:48") (ConceptNode "free-tree:n7:minM48")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:48") (NumberNode 4) (NumberNode 1)))
(InheritanceLink (ConceptNode "free-tree:n7:minM49") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM49") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:49") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:49") (NumberNode 49)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:49") (ConceptNode "((()())(()()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:49") (ConceptNode "nestor:3-3")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:49") (ConceptNode "free-tree:n7:minM49")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:49") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 2)))
(InheritanceLink (ConceptNode "matula:51") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:51") (NumberNode 51)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:51") (ConceptNode "(((()()))(()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:51") (ConceptNode "nestor:4-2")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:51") (ConceptNode "free-tree:n7:minM35")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:51") (NumberNode 0) (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:52") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:52") (NumberNode 52)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:52") (ConceptNode "(((())())()())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:52") (ConceptNode "nestor:4-1-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:52") (ConceptNode "free-tree:n7:minM42")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:52") (NumberNode 2) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "free-tree:n7:minM56") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM56") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:56") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:56") (NumberNode 56)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:56") (ConceptNode "((()())()()())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:56") (ConceptNode "nestor:3-1-1-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:56") (ConceptNode "free-tree:n7:minM56")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:56") (NumberNode 3) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:57") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:57") (NumberNode 57)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:57") (ConceptNode "((()()())(()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:57") (ConceptNode "nestor:4-2")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:57") (ConceptNode "free-tree:n7:minM40")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:57") (NumberNode 0) (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:58") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:58") (NumberNode 58)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:58") (ConceptNode "((((()))())())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:58") (ConceptNode "nestor:5-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:58") (ConceptNode "free-tree:n7:minM30")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:58") (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:61") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:61") (NumberNode 61)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:61") (ConceptNode "(((())(())()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:61") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:61") (ConceptNode "free-tree:n7:minM36")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:61") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:62") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:62") (NumberNode 62)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:62") (ConceptNode "(((((()))))())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:62") (ConceptNode "nestor:5-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:62") (ConceptNode "free-tree:n7:minM25")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:62") (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "free-tree:n7:minM64") (ConceptNode "A000055-order-7"))
(MemberLink (ConceptNode "free-tree:n7:minM64") (ConceptNode "system-order-7"))
(InheritanceLink (ConceptNode "matula:64") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:64") (NumberNode 64)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:64") (ConceptNode "(()()()()()())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:64") (ConceptNode "nestor:1-1-1-1-1-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:64") (ConceptNode "free-tree:n7:minM64")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:64") (NumberNode 6)))
(InheritanceLink (ConceptNode "matula:68") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:68") (NumberNode 68)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:68") (ConceptNode "(((()()))()())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:68") (ConceptNode "nestor:4-1-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:68") (ConceptNode "free-tree:n7:minM49")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:68") (NumberNode 2) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:71") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:71") (NumberNode 71)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:71") (ConceptNode "((((()))()()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:71") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:71") (ConceptNode "free-tree:n7:minM40")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:71") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:73") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:73") (NumberNode 73)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:73") (ConceptNode "(((()())(())))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:73") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:73") (ConceptNode "free-tree:n7:minM42")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:73") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:74") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:74") (NumberNode 74)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:74") (ConceptNode "(((())()())())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:74") (ConceptNode "nestor:5-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:74") (ConceptNode "free-tree:n7:minM36")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:74") (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:76") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:76") (NumberNode 76)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:76") (ConceptNode "((()()())()())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:76") (ConceptNode "nestor:4-1-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:76") (ConceptNode "free-tree:n7:minM56")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:76") (NumberNode 2) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:79") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:79") (NumberNode 79)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:79") (ConceptNode "(((((())))()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:79") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:79") (ConceptNode "free-tree:n7:minM35")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:79") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:82") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:82") (NumberNode 82)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:82") (ConceptNode "((((())()))())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:82") (ConceptNode "nestor:5-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:82") (ConceptNode "free-tree:n7:minM30")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:82") (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:83") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:83") (NumberNode 83)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:83") (ConceptNode "((((())(()))))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:83") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:83") (ConceptNode "free-tree:n7:minM27")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:83") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:86") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:86") (NumberNode 86)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:86") (ConceptNode "(((()())())())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:86") (ConceptNode "nestor:5-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:86") (ConceptNode "free-tree:n7:minM42")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:86") (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:89") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:89") (NumberNode 89)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:89") (ConceptNode "(((())()()()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:89") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:89") (ConceptNode "free-tree:n7:minM48")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:89") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:101") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:101") (NumberNode 101)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:101") (ConceptNode "((((())())()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:101") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:101") (ConceptNode "free-tree:n7:minM42")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:101") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:106") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:106") (NumberNode 106)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:106") (ConceptNode "((()()()())())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:106") (ConceptNode "nestor:5-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:106") (ConceptNode "free-tree:n7:minM48")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:106") (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:107") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:107") (NumberNode 107)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:107") (ConceptNode "(((()())()()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:107") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:107") (ConceptNode "free-tree:n7:minM56")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:107") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:109") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:109") (NumberNode 109)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:109") (ConceptNode "(((((()))())))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:109") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:109") (ConceptNode "free-tree:n7:minM30")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:109") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:118") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:118") (NumberNode 118)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:118") (ConceptNode "((((()())))())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:118") (ConceptNode "nestor:5-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:118") (ConceptNode "free-tree:n7:minM35")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:118") (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:127") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:127") (NumberNode 127)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:127") (ConceptNode "((((((()))))))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:127") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:127") (ConceptNode "free-tree:n7:minM25")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:127") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:131") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:131") (NumberNode 131)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:131") (ConceptNode "((()()()()()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:131") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:131") (ConceptNode "free-tree:n7:minM64")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:131") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:134") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:134") (NumberNode 134)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:134") (ConceptNode "(((()()()))())")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:134") (ConceptNode "nestor:5-1")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:134") (ConceptNode "free-tree:n7:minM40")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:134") (NumberNode 1) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:139") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:139") (NumberNode 139)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:139") (ConceptNode "((((()()))()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:139") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:139") (ConceptNode "free-tree:n7:minM49")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:139") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:157") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:157") (NumberNode 157)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:157") (ConceptNode "((((())()())))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:157") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:157") (ConceptNode "free-tree:n7:minM36")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:157") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:163") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:163") (NumberNode 163)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:163") (ConceptNode "(((()()())()))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:163") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:163") (ConceptNode "free-tree:n7:minM56")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:163") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:179") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:179") (NumberNode 179)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:179") (ConceptNode "(((((())()))))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:179") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:179") (ConceptNode "free-tree:n7:minM30")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:179") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:191") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:191") (NumberNode 191)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:191") (ConceptNode "((((()())())))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:191") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:191") (ConceptNode "free-tree:n7:minM42")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:191") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:241") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:241") (NumberNode 241)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:241") (ConceptNode "(((()()()())))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:241") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:241") (ConceptNode "free-tree:n7:minM48")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:241") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:277") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:277") (NumberNode 277)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:277") (ConceptNode "(((((()())))))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:277") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:277") (ConceptNode "free-tree:n7:minM35")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:277") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(InheritanceLink (ConceptNode "matula:331") (ConceptNode "A000081-order-7"))
(EvaluationLink
  (PredicateNode "has-matula-number")
  (ListLink (ConceptNode "matula:331") (NumberNode 331)))
(EvaluationLink
  (PredicateNode "has-bracket-form")
  (ListLink (ConceptNode "matula:331") (ConceptNode "((((()()()))))")))
(EvaluationLink
  (PredicateNode "nestor-fiber-of")
  (ListLink (ConceptNode "matula:331") (ConceptNode "nestor:6")))
(EvaluationLink
  (PredicateNode "otter-quotient-orbit")
  (ListLink (ConceptNode "matula:331") (ConceptNode "free-tree:n7:minM40")))
(EvaluationLink
  (PredicateNode "matula-incidence-vector")
  (ListLink (ConceptNode "matula:331") (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 0) (NumberNode 1)))
(EvaluationLink
  (PredicateNode "otter-order-summary")
  (ListLink (ConceptNode "system-order-7") (NumberNode 48) (NumberNode 11) (NumberNode 11)))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:25") (ConceptNode "6T5-2-2")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:25") (ConceptNode "Physical Action, Drawing on Routines, Routines Filled by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:27") (ConceptNode "6T3-3-2")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:27") (ConceptNode "Idea Transference, Facing Routines, Routines Filled by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:30") (ConceptNode "6T5-3-2")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:30") (ConceptNode "Physical Action, Facing Routines, Routines Filled by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:33") (ConceptNode "6T9-3-2")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:33") (ConceptNode "Universal Hierarchy, Facing Routines, Routines Filled by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:35") (ConceptNode "6T4-2-2")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:35") (ConceptNode "Organized Input, Drawing on Routines, Routines Filled by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:36") (ConceptNode "6T3-3-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:36") (ConceptNode "Idea Transference, Facing Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:39") (ConceptNode "6T8-3-2")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:39") (ConceptNode "Balanced Response, Facing Routines, Routines Filled by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:40") (ConceptNode "6T5-3-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:40") (ConceptNode "Physical Action, Facing Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:42") (ConceptNode "6T4-3-2")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:42") (ConceptNode "Organized Input, Facing Routines, Routines Filled by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:44") (ConceptNode "6T9-3-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:44") (ConceptNode "Universal Hierarchy, Facing Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:46") (ConceptNode "6T3-1-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:46") (ConceptNode "Idea Transference, Held in Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:47") (ConceptNode "6T5-2-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:47") (ConceptNode "Physical Action, Drawing on Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:48") (ConceptNode "6T1-3-2")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:48") (ConceptNode "Perception of Need, Facing Routines, Routines Filled by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:49") (ConceptNode "6T4-2-4")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:49") (ConceptNode "Organized Input, Drawing on Routines, Routines and Form Side by Side")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:51") (ConceptNode "6T7-3-2")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:51") (ConceptNode "Quantized Memory, Facing Routines, Routines Filled by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:52") (ConceptNode "6T8-3-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:52") (ConceptNode "Balanced Response, Facing Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:56") (ConceptNode "6T4-3-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:56") (ConceptNode "Organized Input, Facing Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:57") (ConceptNode "6T6-3-2")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:57") (ConceptNode "Corporeal Body, Facing Routines, Routines Filled by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:58") (ConceptNode "6T5-1-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:58") (ConceptNode "Physical Action, Held in Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:61") (ConceptNode "6T3-3-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:61") (ConceptNode "Idea Transference, Facing Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:62") (ConceptNode "6T9-1-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:62") (ConceptNode "Universal Hierarchy, Held in Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:64") (ConceptNode "6T1-3-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:64") (ConceptNode "Perception of Need, Facing Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:68") (ConceptNode "6T7-3-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:68") (ConceptNode "Quantized Memory, Facing Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:71") (ConceptNode "6T5-3-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:71") (ConceptNode "Physical Action, Facing Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:73") (ConceptNode "6T4-2-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:73") (ConceptNode "Organized Input, Drawing on Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:74") (ConceptNode "6T2-1-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:74") (ConceptNode "Idea Creation, Held in Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:76") (ConceptNode "6T6-3-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:76") (ConceptNode "Corporeal Body, Facing Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:79") (ConceptNode "6T9-3-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:79") (ConceptNode "Universal Hierarchy, Facing Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:82") (ConceptNode "6T8-1-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:82") (ConceptNode "Balanced Response, Held in Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:83") (ConceptNode "6T3-1-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:83") (ConceptNode "Idea Transference, Held in Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:86") (ConceptNode "6T4-1-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:86") (ConceptNode "Organized Input, Held in Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:89") (ConceptNode "6T1-2-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:89") (ConceptNode "Perception of Need, Drawing on Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:101") (ConceptNode "6T8-3-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:101") (ConceptNode "Balanced Response, Facing Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:106") (ConceptNode "6T1-1-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:106") (ConceptNode "Perception of Need, Held in Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:107") (ConceptNode "6T4-3-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:107") (ConceptNode "Organized Input, Facing Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:109") (ConceptNode "6T5-1-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:109") (ConceptNode "Physical Action, Held in Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:118") (ConceptNode "6T7-1-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:118") (ConceptNode "Quantized Memory, Held in Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:127") (ConceptNode "6T9-1-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:127") (ConceptNode "Universal Hierarchy, Held in Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:131") (ConceptNode "6T1-3-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:131") (ConceptNode "Perception of Need, Facing Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:134") (ConceptNode "6T6-1-3")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:134") (ConceptNode "Corporeal Body, Held in Routines, Answered by Form")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:139") (ConceptNode "6T7-3-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:139") (ConceptNode "Quantized Memory, Facing Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:157") (ConceptNode "6T2-1-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:157") (ConceptNode "Idea Creation, Held in Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:163") (ConceptNode "6T6-3-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:163") (ConceptNode "Corporeal Body, Facing Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:179") (ConceptNode "6T8-1-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:179") (ConceptNode "Balanced Response, Held in Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:191") (ConceptNode "6T4-1-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:191") (ConceptNode "Organized Input, Held in Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:241") (ConceptNode "6T1-1-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:241") (ConceptNode "Perception of Need, Held in Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:277") (ConceptNode "6T7-1-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:277") (ConceptNode "Quantized Memory, Held in Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "has-term-code")
  (ListLink (ConceptNode "matula:331") (ConceptNode "6T6-1-1")))
(EvaluationLink
  (PredicateNode "has-term-name")
  (ListLink (ConceptNode "matula:331") (ConceptNode "Corporeal Body, Held in Routines, Within the Body")))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:25") (ConceptNode "matula:33") (NumberNode 5)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:27") (ConceptNode "matula:46") (NumberNode 3)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:30") (ConceptNode "matula:47") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:30") (ConceptNode "matula:58") (NumberNode 3)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:30") (ConceptNode "matula:39") (NumberNode 5)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:33") (ConceptNode "matula:62") (NumberNode 3)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:33") (ConceptNode "matula:25") (NumberNode 11)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:35") (ConceptNode "matula:51") (NumberNode 5)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:35") (ConceptNode "matula:44") (NumberNode 7)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:36") (ConceptNode "matula:61") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:36") (ConceptNode "matula:74") (NumberNode 3)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:39") (ConceptNode "matula:82") (NumberNode 3)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:39") (ConceptNode "matula:30") (NumberNode 13)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:40") (ConceptNode "matula:71") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:40") (ConceptNode "matula:57") (NumberNode 5)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:42") (ConceptNode "matula:73") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:42") (ConceptNode "matula:86") (NumberNode 3)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:42") (ConceptNode "matula:52") (NumberNode 7)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:44") (ConceptNode "matula:79") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:44") (ConceptNode "matula:35") (NumberNode 11)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:46") (ConceptNode "matula:83") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:46") (ConceptNode "matula:27") (NumberNode 23)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:47") (ConceptNode "matula:30") (NumberNode 47)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:48") (ConceptNode "matula:89") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:48") (ConceptNode "matula:106") (NumberNode 3)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:49") (ConceptNode "matula:68") (NumberNode 7)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:51") (ConceptNode "matula:118") (NumberNode 3)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:51") (ConceptNode "matula:35") (NumberNode 17)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:52") (ConceptNode "matula:101") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:52") (ConceptNode "matula:42") (NumberNode 13)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:56") (ConceptNode "matula:107") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:56") (ConceptNode "matula:76") (NumberNode 7)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:57") (ConceptNode "matula:134") (NumberNode 3)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:57") (ConceptNode "matula:40") (NumberNode 19)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:58") (ConceptNode "matula:109") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:58") (ConceptNode "matula:30") (NumberNode 29)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:61") (ConceptNode "matula:36") (NumberNode 61)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:62") (ConceptNode "matula:127") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:62") (ConceptNode "matula:33") (NumberNode 31)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:64") (ConceptNode "matula:131") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:68") (ConceptNode "matula:139") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:68") (ConceptNode "matula:49") (NumberNode 17)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:71") (ConceptNode "matula:40") (NumberNode 71)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:73") (ConceptNode "matula:42") (NumberNode 73)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:74") (ConceptNode "matula:157") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:74") (ConceptNode "matula:36") (NumberNode 37)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:76") (ConceptNode "matula:163") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:76") (ConceptNode "matula:56") (NumberNode 19)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:79") (ConceptNode "matula:44") (NumberNode 79)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:82") (ConceptNode "matula:179") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:82") (ConceptNode "matula:39") (NumberNode 41)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:83") (ConceptNode "matula:46") (NumberNode 83)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:86") (ConceptNode "matula:191") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:86") (ConceptNode "matula:42") (NumberNode 43)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:89") (ConceptNode "matula:48") (NumberNode 89)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:101") (ConceptNode "matula:52") (NumberNode 101)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:106") (ConceptNode "matula:241") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:106") (ConceptNode "matula:48") (NumberNode 53)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:107") (ConceptNode "matula:56") (NumberNode 107)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:109") (ConceptNode "matula:58") (NumberNode 109)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:118") (ConceptNode "matula:277") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:118") (ConceptNode "matula:51") (NumberNode 59)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:127") (ConceptNode "matula:62") (NumberNode 127)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:131") (ConceptNode "matula:64") (NumberNode 131)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:134") (ConceptNode "matula:331") (NumberNode 2)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:134") (ConceptNode "matula:57") (NumberNode 67)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:139") (ConceptNode "matula:68") (NumberNode 139)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:157") (ConceptNode "matula:74") (NumberNode 157)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:163") (ConceptNode "matula:76") (NumberNode 163)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:179") (ConceptNode "matula:82") (NumberNode 179)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:191") (ConceptNode "matula:86") (NumberNode 191)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:241") (ConceptNode "matula:106") (NumberNode 241)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:277") (ConceptNode "matula:118") (NumberNode 277)))
(EvaluationLink
  (PredicateNode "flips-to")
  (ListLink (ConceptNode "matula:331") (ConceptNode "matula:134") (NumberNode 331)))
