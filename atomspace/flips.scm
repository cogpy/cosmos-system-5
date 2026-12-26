;;; Questions about flips, for the terms in system6_terms.scm.
;;;
;;;     (load "atomspace/flips.scm")          ; from the root of this repository
;;;     (flips-from "6T4-2-2")                ; what one flip can turn it into
;;;     (flip-path "6T4-2-2" "6T9-3-1")       ; the way from one term to another, or #f
;;;
;;; A flip turns one circle of a term inside out: see docs/FLIPS.md.

(use-modules (opencog) (opencog exec) (srfi srfi-1))
(define here (dirname (or (current-filename) "atomspace/flips.scm")))
(primitive-load (string-append here "/system6_terms.scm"))

(define (answers query)
  "What a query finds, as a plain list of atoms."
  (cog-value->list (cog-execute! query)))

(define (term-of code)
  "The atom with this code, such as 6T4-2-2."
  (let ((found (answers (Meet (TypedVariable (Variable "$term") (Type 'ConceptNode))
                              (Evaluation (Predicate "has-term-code") (List (Variable "$term") (Concept code)))))))
    (if (null? found) (error "No term has the code" code) (car found))))

(define (code-of term)
  (cog-name (car (answers (Meet (TypedVariable (Variable "$code") (Type 'ConceptNode))
                                (Evaluation (Predicate "has-term-code") (List term (Variable "$code"))))))))

(define (neighbours term)
  "The terms that one flip gives."
  (answers (Query (VariableList (TypedVariable (Variable "$to") (Type 'ConceptNode))
                                (TypedVariable (Variable "$circle") (Type 'NumberNode)))
                  (Evaluation (Predicate "flips-to") (List term (Variable "$to") (Variable "$circle")))
                  (Variable "$to"))))

(define (flips-from code)
  "The codes of the terms that one flip gives, in order."
  (sort (map code-of (neighbours (term-of code))) string<?))

(define (flip-path from to)
  "The codes on the way from one term to another. #f if they are in different groups, since no flips join those."
  (let ((goal (term-of to)))
    (let search ((waiting (list (list (term-of from)))) (seen (list (term-of from))))
      (cond ((null? waiting) #f)
            ((equal? (caar waiting) goal) (map code-of (reverse (car waiting))))
            (else (let ((new (lset-difference equal? (neighbours (caar waiting)) seen)))
                    (search (append (cdr waiting) (map (lambda (t) (cons t (car waiting))) new))
                            (append new seen))))))))
