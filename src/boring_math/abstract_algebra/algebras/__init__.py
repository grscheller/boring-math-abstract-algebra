# Copyright 2025-2026 Geoffrey R. Scheller
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Infrastructure to Represent Abstract Algebras
---------------------------------------------

.. admonition:: Concrete representations of abstract algebras

    Mathematically speaking, an **Algebra** is a **set** with a collection
    of closed n-ary operators

    - Usually 1 or 2 binary operations.
    - Zero, one, or two possibly partial functions for inverses.
    - Nullary functions for designated special elements like zero or one.

    **Element:**

    - Elements know the concrete algebra to which they belong.
    - Each element wraps a hashable immutable representation,
      called a ``rep``.
    - Binary operations like ``*`` and ``+`` act on elements, not on
      their representations.

    **Algebra:**

    - Contains a dict of potential elements.
    - Can be used with potentially infinite or continuous algebras.
    - The dict is "quasi-immutable", elements are added in a "natural"
      uniquely deterministic way.
    - Contains user supplied functions and attributes implementing the algebra.
    - An optional many-to-one function ``narrow: rep -> rep`` to "narrow"
      the ``rep`` to a subset of its type.

    .. important::

        **Contract:** an optional ``narrow`` function must

        - be idempotent, ``narrow(narrow(rep)) == narrow(rep)``
        - respect every supplied operation, for example
          ``narrow(add(a, b)) == narrow(add(narrow(a), narrow(b)))``,
          and likewise for ``mult``, ``negate`` and ``invert``

        Then results do not depend on which ``rep`` was used for an
        element. Reduction modulo ``n`` satisfies both conditions.
        Equalities in the contracts of the individual algebras are
        between narrowed reps.

    The idea is that

    - An element knows the top level concrete algebra to which it belongs.
    - Each element wraps a hashable representation, called a ``rep``.
    - One-to-one correspondence between elements and narrowed ``rep`` values.
    - Algebra operations act on the elements themselves, not on their reps.
    - Algebras know how to manipulate the representations of their elements.

      - Supplied functions take ``rep`` parameters and return ``rep`` values.
      - Supplied attributes are ``rep`` valued.

    **Implementation Details**

    - **BaseSet:** Abstract base class for algebras.
    - **BaseElement:** Abstract base class for elements of algebras.
    - **NaturalMapping:** Protocol for the algebra's dict of elements.
      It supports read access, and its only method for adding entries
      is ``setdefault``. A ``dict`` satisfies it.

"""

from abc import ABC, abstractmethod
from collections.abc import Callable, Container, Hashable, Iterable, Sized
from types import NotImplementedType
from typing import Protocol, Self, runtime_checkable


@runtime_checkable
class NaturalMapping[K: Hashable, V](Sized, Iterable[K], Container[K], Protocol):
    """
    .. admonition:: natural mapping

        Protocol for the algebra's dict of elements. Like
        ``collections.abc.Mapping`` it supports read access. Its
        only method for adding entries is ``setdefault``. Through
        this interface entries are added but never changed or removed.

        .. note::

            The idea behind this protocol is to allow dict-like objects
            to be extended in a "natural" deterministic way. An element
            is added once, keyed by its narrowed ``rep``, and never
            replaced.

        .. tip::

            A ``dict`` satisfies this interface. Type checkers flag
            any attempt to change a mapping typed as ``NaturalMapping``
            other than through ``setdefault``.

    """

    def __getitem__(self, key: K, /) -> V: ...
    def setdefault(self, key: K, default: V, /) -> V: ...


class BaseElement[H: Hashable](ABC):
    def __init__(
        self,
        rep: H,
        algebra: BaseSet[H],
    ) -> None:
        """
        .. admonition:: abstract base class for algebra element

            :param rep: Representation, narrowed by the algebra to the
                        element's canonical ``rep``.
            :param algebra: Algebra to which the element belongs.

        """
        self._rep = algebra._narrow(rep)
        self._algebra = algebra

    @abstractmethod
    def __str__(self) -> str: ...

    def __call__(self) -> H:
        """
        .. admonition:: call

            :returns: A reference to the element's representation

            .. warning::

                A trade off is being made in favor of efficiency over
                encapsulation. An actual reference to the wrapped rep
                is returned to eliminate the overhead of a copy.

        """
        return self._rep

    def __eq__(self, right: object) -> bool:
        """
        .. admonition:: equality comparison

            :param right: Object to be compared with.
            :returns: True if both are algebra elements and the reps
                      compare as equal and are of the same invariant type.

            .. warning::

                Elements from different algebras can compare equal.

                Also, any sort of difference in rep narrowing is not
                taken into consideration.

        """
        if not isinstance(right, type(self)):
            return False
        if self is right:
            return True
        return (rep_self := self()) == (rep_right := right()) and type(
            rep_self
        ) is type(rep_right)

    def __hash__(self) -> int:
        """
        .. admonition:: hash

            :returns: The hash of the element's rep.

            .. note::

                Consistent with ``__eq__``, equal elements have equal
                reps and therefore equal hashes. This lets elements be
                members of sets and keys of dicts.

        """
        return hash(self._rep)

    def __add__(self, right: object) -> Self | NotImplementedType:
        return NotImplemented

    def __mul__(self, right: object) -> Self | NotImplementedType:
        return NotImplemented

    def __pow__(self, n: int) -> Self | NotImplementedType:
        return NotImplemented

    def __neg__(self) -> Self:
        msg = 'Negation not defined on the algebra'
        raise TypeError(msg)

    def __sub__(self, right: object) -> Self | NotImplementedType:
        return NotImplemented

    def __truediv__(self, right: object) -> Self | NotImplementedType:
        return NotImplemented


class BaseSet[H: Hashable](ABC):
    def __init__(self, narrow: Callable[[H], H] | None = None) -> None:
        self._mult: Callable[[H, H], H] | None = None
        self._one: H | None = None
        self._inv: Callable[[H], H] | None = None
        self._add: Callable[[H, H], H] | None = None
        self._zero: H | None = None
        self._neg: Callable[[H], H] | None = None
        self._elements: NaturalMapping[H, BaseElement[H]] = {}
        if narrow is None:
            self._narrow: Callable[[H], H] = lambda h: h
        else:
            self._narrow = narrow

    @abstractmethod
    def __call__(self, rep: H) -> BaseElement[H]:
        """
        .. admonition:: add element

            Add the unique element to the concrete algebra with the
            given, perhaps narrowed, rep in a uniquely deterministic way.

            :param rep: Representation to add if not already present.
            :returns: The unique element added.

        """
        ...

    def __eq__(self, right: object) -> bool:
        """
        .. admonition:: equality comparison

            :param right: Object being compared to.
            :returns: True only if right is the same concrete algebra.

        """
        return self is right

    def narrow_rep_type(self, rep: H) -> H:
        """
        .. admonition:: narrow rep

            Narrow a ``rep`` with the algebra's many-to-one narrowing
            function.

            :param rep: Hashable value of type ``H``.
            :returns: The canonical narrowed ``rep``.

        """
        return self._narrow(rep)


# Import concrete implementations after abstract class definitions above
from .abelian_group import AbelianGroup, AbelianGroupElement
from .commutative_monoid import CommutativeMonoid, CommutativeMonoidElement
from .commutative_ring import CommutativeRing, CommutativeRingElement
from .commutative_semigroup import CommutativeSemigroup, CommutativeSemigroupElement
from .field import Field, FieldElement
from .group import Group, GroupElement
from .monoid import Monoid, MonoidElement
from .ring import Ring, RingElement
from .semigroup import Semigroup, SemigroupElement

__all__ = [
    'BaseSet',
    'BaseElement',
    'Semigroup',
    'SemigroupElement',
    'Monoid',
    'MonoidElement',
    'Group',
    'GroupElement',
    'CommutativeSemigroup',
    'CommutativeSemigroupElement',
    'CommutativeRing',
    'CommutativeRingElement',
    'CommutativeMonoid',
    'CommutativeMonoidElement',
    'AbelianGroup',
    'AbelianGroupElement',
    'Ring',
    'RingElement',
    'Field',
    'FieldElement',
]
