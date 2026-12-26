;;; Questions about the 36 sequences of A Pattern Language, from apl_terms.scm.
;;;
;;;     (load "atomspace/apl.scm")            ; from the root of this repository
;;;     (sequences-of-kind "closed")          ; the sequences that must be closed, by number
;;;     (tops-of 29)                          ; its patterns with nothing larger in the sequence
;;;     (term-of-sequence 29)                 ; its term, in the nearest reading
;;;     (same-shape 3)                        ; other sequences with that term
;;;     (one-flip-from 28)                    ; sequences whose terms are one flip away
;;;
;;; The names are those of cogpy/cog253, so opencog_atomese/pattern_language.scm from that
;;; repository can be loaded as well, for the titles and texts of the patterns.

(use-modules (opencog) (opencog exec) (srfi srfi-1))
(primitive-load (string-append (dirname (or (current-filename) "atomspace/apl.scm")) "/apl_terms.scm"))

(define (matching predicate first second)
  "The atoms that fill the place of x in a statement (predicate first second). One of the two is the variable x."
  (cog-value->list (cog-execute! (Meet (TypedVariable (Variable "$x") (Type 'ConceptNode))
                                       (Evaluation (Predicate predicate) (List first second))))))
(define x (Variable "$x"))

(define (number-in atom)
  "159 from Pattern-159, and 29 from Sequence-29-Let the structure grow ..."
  (string->number (cadr (string-split (cog-name atom) #\-))))

(define sequence-atoms
  (map (lambda (a) (cons (number-in a) a)) (append-map (lambda (kind) (matching "allows-kind" x (Concept kind)))
                                                       '("closed" "open" "bridge"))))
(define (sequence n) (or (assv-ref sequence-atoms n) (error "There is no sequence" n)))
(define (numbers atoms) (sort (map number-in atoms) <))
(define (matula-of n) (car (matching "nearest-term" (sequence n) x)))
(define (with-term term) (matching "nearest-term" x term))

(define (sequences-of-kind kind)
  "Only the sequences where every way of following the links gives this kind."
  (numbers (filter (lambda (a) (string-prefix? "Sequence-" (cog-name a))) (matching "has-kind" x (Concept kind)))))

(define (tops-of n) (numbers (matching "top-of" x (sequence n))))

(define (term-of-sequence n)
  "Its code and name if it has 4 to 8 patterns, and its Matula number if not. With 7 or 8 the name is that of a family."
  (let ((code (matching "has-term-code" (matula-of n) x)))
    (if (null? code)
        (cog-name (matula-of n))
        (list (cog-name (car code)) (cog-name (car (matching "has-term-name" (matula-of n) x)))))))

(define (same-shape n) (delv n (numbers (with-term (matula-of n)))))

(define (one-flip-from n)
  (numbers (append-map with-term
    (cog-value->list (cog-execute! (Query (VariableList (TypedVariable x (Type 'ConceptNode)) (TypedVariable (Variable "$p") (Type 'NumberNode)))
                                          (Evaluation (Predicate "flips-to") (List (matula-of n) x (Variable "$p")))
                                          x))))))
