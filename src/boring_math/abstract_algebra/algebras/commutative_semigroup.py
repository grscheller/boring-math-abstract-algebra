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
Commutative Semigroup
---------------------

.. admonition:: Commutative Semigroup

    Mathematically a Commutative Semigroup is a set ``S`` along with an
    associative and commutative binary operation ``+``,

    ``(∀x, y, z ∈ S)(x+(y+z) = (x+y)+z)``

    ``(∀x, y ∈ S)(x+y = y+x)``

    .. important::

        **Contract:** CommutativeSemigroup initializer parameters must have

        - **add** closed, commutative and associative on reps

"""

from collections.abc import Callable, Hashable
from types import NotImplementedType
from typing import Self, cast

from pythonic_fp.fptools.function import compose, partial

from . import BaseElement, BaseSet

__all__ = ['CommutativeSemigroup', 'CommutativeSemigroupElement']


class CommutativeSemigroupElement[H: Hashable](BaseElement[H]):
    def __init__(
        self,
        rep: H,
        algebra: CommutativeSemigroup[H],
    ) -> None:
        super().__init__(rep, algebra)

    def __str__(self) -> str:
        """
        .. admonition:: user string

            Construct the string 'CommutativeSemigroupElement<rep_str>'
            where rep_str = str(rep).

            :returns: A string meaningful to an end user.

        """
        return f'CommutativeSemigroupElement<{self._rep!s}>'

    def __add__(self, right: object) -> Self | NotImplementedType:
        """
        .. admonition:: add

            Add two elements of the same concrete algebra together.

            :param right: Another element within the same algebra.
            :returns: The sum ``self + right``, otherwise ``NotImplemented``.
            :raises ValueError: If ``self`` and ``right`` are same type but
                                different concrete algebras.
            :raises TypeError: If addition not defined on the algebra of the elements.

        """
        if isinstance(right, type(self)):
            algebra = self._algebra
            if algebra is right._algebra:
                if (add := algebra._add) is not None:
                    return cast(Self, algebra(add(self(), right())))
                else:
                    msg = 'Addition not defined on the algebra of the elements'
                    raise TypeError(msg)
            else:
                msg = 'Addition must be between elements of the same concrete algebra'
                raise ValueError(msg)
        return NotImplemented

    def __mul__(self, n: object) -> Self | NotImplementedType:
        """
        .. admonition:: mul

            Integer multiple of the element, the sum of ``n > 0`` copies
            of the element.

            :param n: A positive integer.
            :returns: The sum of ``n`` copies of ``self``, otherwise
                      ``NotImplemented``.
            :raises ValueError: If ``n <= 0``.
            :raises TypeError: If the algebra lacks an addition method.
            :raises TypeError: If ``n`` is an element of the algebra, since
                               element multiplication is not defined.

        """
        algebra = self._algebra
        if isinstance(n, int):
            if n > 0:
                if (add := algebra._add) is None:
                    raise TypeError('Algebra has no addition method')
                r = (r1 := self())
                while n > 1:
                    r, n = add(r1, r), n - 1
                return cast(Self, algebra(r))
            msg = f'For a commutative semigroup n>0, but n={n} was given'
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


class CommutativeSemigroup[H: Hashable](BaseSet[H]):
    def __init__(
        self,
        add: Callable[[H, H], H],
        narrow: Callable[[H], H] | None = None,
    ) -> None:
        """
        .. admonition:: init

            :param add: Closed, commutative and associative function on reps.
            :param narrow: Optional many-to-one function choosing the canonical
                           ``rep`` of each element, like a representative of a coset.

        """
        super().__init__(narrow=narrow)
        self._add = lambda left, right: compose(partial(add, left), self._narrow)(right)

    def __call__(self, rep: H) -> CommutativeSemigroupElement[H]:
        """
        .. admonition:: call

            Return the unique element of the commutative semigroup with the given ``rep``,
            after narrowing, adding it to the commutative semigroup if not already present.

            :param rep: Representation of the element.
            :returns: The unique element with that narrowed representation.

        """
        rep = self._narrow(rep)
        return cast(
            CommutativeSemigroupElement[H],
            self._elements.setdefault(
                rep,
                CommutativeSemigroupElement(rep, self),
            ),
        )
