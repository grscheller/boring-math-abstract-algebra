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
Commutative Monoid
------------------

.. admonition:: Commutative Monoid

    Mathematically a Commutative Monoid is a Commutative Semigroup ``M``
    with an identity element ``u``,

    ``(∃u ∈ M)(∀m ∈ M)(u+m = m)``

    When such an identity element exists, it is necessarily unique.

    .. important::

        **Contract:** CommutativeMonoid initializer parameters must have

        - **add** closed, commutative and associative on reps
        - **zero** an identity on reps, ``add(rep, zero) == rep``

"""

from collections.abc import Callable, Hashable
from types import NotImplementedType
from typing import Self, cast

from .commutative_semigroup import CommutativeSemigroup, CommutativeSemigroupElement

__all__ = ['CommutativeMonoid', 'CommutativeMonoidElement']


class CommutativeMonoidElement[H: Hashable](CommutativeSemigroupElement[H]):
    def __init__(
        self,
        rep: H,
        algebra: CommutativeMonoid[H],
    ) -> None:
        super().__init__(rep, algebra)

    def __str__(self) -> str:
        """
        .. admonition:: user string

            Construct string 'CommutativeMonoidElement<rep_str>' where
            rep_str = str(rep).

            :returns: A string meaningful to an end user.

        """
        return f'CommutativeMonoidElement<{self._rep!s}>'

    def __mul__(self, n: object) -> Self | NotImplementedType:
        """
        .. admonition:: mul

            Integer multiple of the element, the sum of ``n >= 0`` copies
            of the element.

            :param n: A non-negative integer.
            :returns: The sum of ``n`` copies of ``self``, ``zero`` when
                      ``n == 0``, otherwise ``NotImplemented``.
            :raises ValueError: If ``n < 0``.
            :raises TypeError: If the algebra lacks an addition method or an
                               additive identity.
            :raises TypeError: If ``n`` is an element of the algebra, since
                               element multiplication is not defined.

        """
        if isinstance(n, int):
            algebra = self._algebra
            if n >= 0:
                if (zero := algebra._zero) is None:
                    raise TypeError('Algebra has no additive identity')
                if (add := algebra._add) is None:
                    raise TypeError('Algebra has no add method')
                r, r1 = zero, self()
                while n > 0:
                    r, n = add(r, r1), n - 1
                return cast(Self, algebra(r))
            msg = f'For a commutative monoid n>=0, but n={n} was given'
            raise ValueError(msg)
        if isinstance(n, type(self)):
            msg = 'Element multiplication not defined on algebra'
            raise TypeError(msg)
        return NotImplemented

    def __rmul__(self, left: object) -> Self | NotImplementedType:
        """``n * x`` for an int ``n``; same as ``x * n``."""
        if isinstance(left, int):
            return self.__mul__(left)
        return NotImplemented


class CommutativeMonoid[H: Hashable](CommutativeSemigroup[H]):
    def __init__(
        self,
        add: Callable[[H, H], H],
        zero: H,
        narrow: Callable[[H], H] | None = None,
    ):
        """
        .. admonition:: init

            :param add: Closed, commutative and associative function on reps.
            :param zero: Representation for additive identity.
            :param narrow: Optional many-to-one function choosing the canonical
                           ``rep`` of each element, like a representative of a coset.

        """
        super().__init__(add=add, narrow=narrow)
        self._zero = self._narrow(zero)

    def __call__(self, rep: H) -> CommutativeMonoidElement[H]:
        """
        .. admonition:: call

            Return the unique element of the commutative monoid with the given ``rep``,
            after narrowing, adding it to the commutative monoid if not already present.

            :param rep: Representation of the element.
            :returns: The unique element with that narrowed representation.

        """
        rep = self._narrow(rep)
        return cast(
            CommutativeMonoidElement[H],
            self._elements.setdefault(
                rep,
                CommutativeMonoidElement(rep, self),
            ),
        )
