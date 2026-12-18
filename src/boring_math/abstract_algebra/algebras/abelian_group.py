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
Abelian Group
-------------

.. admonition:: Abelian Group

    Mathematically an Abelian Group is a Commutative Monoid ``G`` all of
    whose elements have additive inverses,

    ``(∀g ∈ G)(∃h ∈ G)(g+h = 0)``, where ``0`` is the identity.

    .. note::

        Addition is used for the group operation.

    .. important::

        **Contract:** AbelianGroup initializer parameters must have

        - **add** closed, commutative and associative on reps
        - **zero** an identity on reps, ``add(rep, zero) == rep``
        - **negate** gives additive inverses, ``add(rep, negate(rep)) == zero``

"""

from collections.abc import Callable, Hashable
from types import NotImplementedType
from typing import Self, cast

from pythonic_fp.fptools.function import compose

from .commutative_monoid import CommutativeMonoid, CommutativeMonoidElement

__all__ = ['AbelianGroup', 'AbelianGroupElement']


class AbelianGroupElement[H: Hashable](CommutativeMonoidElement[H]):
    def __init__(
        self,
        rep: H,
        algebra: AbelianGroup[H],
    ) -> None:
        """
        .. admonition:: init

            :param rep: Representation, narrowed by the group to the
                        element's canonical ``rep``.
            :param algebra: Abelian group to which the element belongs.

        """
        super().__init__(rep, algebra)

    def __str__(self) -> str:
        """
        .. admonition:: user string

            Construct string 'AbelianGroupElement<rep_str>' where
            rep_str = str(rep).

            :returns: A string meaningful to an end user.

        """
        return f'AbelianGroupElement<{self._rep!s}>'

    def __mul__(self, n: object) -> Self | NotImplementedType:
        """
        .. admonition:: mul

            Integer multiple of the element. For ``n >= 0`` the sum of
            ``n`` copies of the element, for ``n < 0`` the sum of ``-n``
            copies of its negative.

            :param n: An integer.
            :returns: The integer multiple ``n*self``, ``zero`` when ``n == 0``,
                      otherwise ``NotImplemented``.
            :raises TypeError: If the algebra lacks an addition method or an
                               additive identity.
            :raises ValueError: If ``n < 0`` and the algebra lacks negation.
            :raises TypeError: If ``n`` is an element of the algebra, since
                               element multiplication is not defined.

        """
        if isinstance(n, int):
            algebra = self._algebra
            if n >= 0:
                if (add := algebra._add) is None:
                    raise TypeError('Algebra has no addition method')
                if (zero := algebra._zero) is None:
                    raise TypeError('Algebra has no additive identity')
                r, r1 = zero, self()
                while n > 0:
                    r, n = add(r, r1), n - 1
                return cast(Self, algebra(r))
            else:
                g = (g_neg := -self)
                while n < -1:
                    g, n = g + g_neg, n + 1
                return g
        if isinstance(n, type(self)):
            msg = 'Element multiplication not defined on algebra'
            raise TypeError(msg)
        return NotImplemented

    def __rmul__(self, left: object) -> Self | NotImplementedType:
        """``n * x`` for an int ``n``; same as ``x * n``."""
        if isinstance(left, int):
            return self.__mul__(left)
        return NotImplemented

    def __neg__(self) -> Self:
        """
        .. admonition:: negate element

            :returns: The unique additive inverse element to ``self``.
            :raises ValueError: If algebra fails to have additive inverses.

        """
        algebra = self._algebra
        if (negate := algebra._neg) is None:
            raise ValueError('Algebra addition not negatable')
        return cast(Self, algebra(negate(self())))

    def __sub__(self, right: object) -> Self | NotImplementedType:
        """
        .. admonition:: sub

            Subtract an element of the same concrete algebra,
            ``self + (-right)``.

            :param right: Another element of the same concrete algebra.
            :returns: The difference, otherwise ``NotImplemented``.
            :raises ValueError: If ``right`` is an element of a different
                                concrete algebra of the same type.

        """
        if isinstance(right, type(self)):
            return self + (-right)
        return NotImplemented


class AbelianGroup[H: Hashable](CommutativeMonoid[H]):
    def __init__(
        self,
        add: Callable[[H, H], H],
        zero: H,
        negate: Callable[[H], H],
        narrow: Callable[[H], H] | None = None,
    ):
        """
        .. admonition:: init

            :param add: Closed, commutative and associative function on reps.
            :param zero: Representation for additive identity.
            :param negate: Function mapping element representation to the
                           representation of corresponding negated element.
            :param narrow: Optional many-to-one function choosing the canonical
                           ``rep`` of each element, like a representative of a coset.

        """
        super().__init__(add=add, zero=zero, narrow=narrow)
        self._neg = compose(negate, self._narrow)

    def __call__(self, rep: H) -> AbelianGroupElement[H]:
        """
        .. admonition:: call

            Return the unique element of the abelian group with the given ``rep``,
            after narrowing, adding it to the abelian group if not already present.

            :param rep: Representation of the element.
            :returns: The unique element with that narrowed representation.

        """
        rep = self._narrow(rep)
        return cast(
            AbelianGroupElement[H],
            self._elements.setdefault(
                rep,
                AbelianGroupElement(rep, self),
            ),
        )
