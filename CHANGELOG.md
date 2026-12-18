# CHANGELOG

PyPI pythonic-fp-protocols project.

## Semantic Versioning

Strict 3 digit semantic versioning.

- **MAJOR** version incremented for incompatible API changes
- **MINOR** version incremented for backward compatible added functionality
- **PATCH** version incremented for backward compatible bug fixes

See [Semantic Versioning 2.0.0](https://semver.org).

## Releases and Important Milestones

### PyPI Released 5.2.0 - 2026-12-TBA

Worked on

- NotImplemented operator protocol
- CommutativeRing exports
- Documentation improvements
- Claude AI docstring code review
- added stub modules for actions and laws

#### User-visible changes

- `CommutativeRing` and `CommutativeRingElement` are now exported from
  `boring_math.abstract_algebra.algebras`.
- **Changed argument order:** `CommutativeRing` now takes
  `(add, mult, one, zero, negate, narrow)`, matching `Ring`. In 5.1.x it
  took `(mult, add, ...)`. Code that imported it from
  `algebras.commutative_ring` and passed arguments positionally will
  silently compute wrong results; use keyword arguments or swap them.
- Operators `+`, `-`, `*` and `/` now return `NotImplemented` for
  operands they don't support, so another type's reflected operator
  (`__radd__`, `__rmul__`, ...) can handle the operation. If none does,
  Python raises its standard `TypeError`.
- `CommutativeMonoidElement * element` now raises `TypeError` instead of
  `ValueError`, consistent with the other algebras.
- New stub subpackages `boring_math.abstract_algebra.actions` and
  `boring_math.abstract_algebra.laws`; they contain no API yet.

#### Return NotImplemented for unsupported + and - operands

CommutativeSemigroupElement.__add__ and AbelianGroupElement.__sub__
now accept right: object and return NotImplemented for operands they
don't handle; removed __radd__, Python's default TypeError suffices.
BaseElement operator stubs take right: object to match overrides.
GroupElement.__pow__ negative powers now loop on reps, like
FieldElement.__pow__, removing a Self | NotImplementedType mismatch.

#### Code cleanup
    
- SemigroupElement.__mul__ no longer ends with a raise
    
#### Minor docstring improvement for four algebras modules
    
- commutative_semigroup.py
- field.py
- ring.py
- semigroup.py

#### TODO

On next major release, make Field arg order consistent with rest.

### PyPI Released 5.1.1 - 2026-12-07

Fixed typo.

Also, Ruff more opinionated from a year ago. Typing updates
from LSP feedback.

### PyPI Released 5.1.0 - 2026-12-07

Two bugs fixed and test tests/elements/test_element_identity.py added to
test suite that would have caught them.

g ** -1 bypassed interning (a real bug). GroupElement.__pow__ builds the
inverse with type(self)(invert(self()), algebra), which skips algebra(...).
In ℤ₅,  `G(2) ** -1` is `G(3)` is `False`, though == is True. For `n < −1`
the loop's `g * g_inv` goes back through algebra(), so only n = −1 hands
back an un-interned duplicate. AbelianGroupElement uses -self, which
interns correctly. The fix is to use algebra(invert(self())).

Elements were unhashable. BaseElement defines __eq__ without __hash__,
so Python sets __hash__ = None, and hash(G(2)) raises TypeError. Elements
can't be put in sets or use them as dict keys. Future plans for subgroups,
cosets, orbits under group actions, and Sylow subgroups all want sets
of elements. Adding def __hash__(self): return hash(self._rep) is
consistent with __eq__ method used since equal elements have equal reps.

Minor bump needed since `BaseSet` and `BaseElement` are no longer
implementation details.

### PyPI Released 5.0.0 - 2026-12-01

Part of the coordinated boring-math 5.0.0 PyPI release. Start of a
new rolling release series capped at `>=5.0,<6`. No API changes.

- requires Python 3.14+, PEP 649/749 deferred annotations
- dependency capped: pythonic-fp-fptools `>=6.2,<7`
- docstrings brought to the current Sphinx standard, fixed
  malformed admonitions
- test dependency group now includes boring-math-number-theory
- docs now built like the Pythonic FP projects: current and
  previous PyPI releases published on GH-Pages

### PyPI version 1.1.0 - 2026-01-17

Narrowed focus to just concrete representations of algebras.

Decided to take a break from abstract algebra for a while. New algebra
efforts will likely be done in new PyPI projects.

### PyPI version 0.1.0 - 2025-12-01

Suspect I am off with my test dependencies in pyproject.toml

### Update - 2025-11-08

- elements
  - elements know the concrete algebra to which they belong
  - they wrap hashable immutable representations
  - binary operations like * and + can act on the elements
    - not their representations
- algebras
  - contain a dict of their potential elements
    - can be used with potentially infinite or continuous algebras
    - the dict is "quasi-immutable"
      - elements are added in a "natural" uniquely deterministic way
  - contain user defined functions and attributes
    - functions take representation valued parameters and return values
    - attributes are `ref` valued

### Update - 2025-10-17

Major increase in my understanding of Protocols.

- decided to move project to Boring Math
- renaming repo pythonic-fp-protocols -> boring-math-abstract-algebra

### Update - 2025-10-13

Narrowing scope of project to just protocols.

- renaming repo to pythonic-fp-protocols
- began work on module pythonic-fp-protocols.algebraic

### Created  - 2025-10-12

Created GitHub repo pythonic-fp-typing for a future PyPI project of that
name.
