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
Semigroup
---------

.. admonition:: Semigroup

    Mathematically a Semigroup is a set ``S`` along with an
    associative binary operation ``*``,

    ``(∀x, y, z ∈ S)(x*(y*z) = (x*y)*z)``

    .. important::

        **Contract:** Semigroup initializer parameters must have

        - **mult** closed and associative on reps,
          ``mult(a, mult(b, c)) == mult(mult(a, b), c)``

"""

from collections.abc import Callable, Hashable
from types import NotImplementedType
from typing import Self, cast

from pythonic_fp.fptools.function import compose, partial

from . import BaseElement, BaseSet

__all__ = ['Semigroup', 'SemigroupElement']


class SemigroupElement[H: Hashable](BaseElement[H]):
    def __init__(
        self,
        rep: H,
        algebra: Semigroup[H],
    ) -> None:
        super().__init__(rep, algebra)

    def __str__(self) -> str:
        """
        .. admonition:: user string

            Construct the string 'SemigroupElement<rep_str>'
            where rep_str = str(rep).

            :returns: A string meaningful to an end user.

        """
        return f'SemigroupElement<{self._rep!s}>'

    def __mul__(self, right: object) -> Self | NotImplementedType:
        """
        .. admonition:: mul

            Multiply two elements of the same concrete algebra.

            :param right: Another element of the same concrete algebra.
            :returns: The product ``self * right``, otherwise ``NotImplemented``.
            :raises ValueError: If ``right`` is an element of a different
                                concrete algebra of the same type.
            :raises ValueError: If the algebra lacks a multiplication method.
            :raises TypeError: If ``right`` is an ``int``, since integer
                               multiples need addition.

        """
        if isinstance(right, type(self)):
            algebra = self._algebra
            if algebra is right._algebra:
                if (mult := algebra._mult) is not None:
                    return cast(Self, algebra(mult(self(), right())))
                else:
                    msg = 'Multiplication not defined on the algebra of the elements'
                    raise ValueError(msg)
            else:
                msg = 'Multiplication must be between elements of the same concrete algebra'
                raise ValueError(msg)

        if isinstance(right, int):
            msg = 'Multiplication by an int not defined since addition not defined'
            raise TypeError(msg)
        return NotImplemented

    def __rmul__(self, left: object) -> Self | NotImplementedType:
        """``n * x`` for an int ``n``; same as ``x * n``."""
        if isinstance(left, int):
            return self.__mul__(left)
        return NotImplemented

    def __pow__(self, n: int) -> Self:
        """
        .. admonition:: pow

            Raise the element to a positive integer power ``n``, the
            product of ``n`` copies of the element.

            :param n: A positive integer power.
            :returns: ``self`` raised to the ``n`` power.
            :raises ValueError: If ``n <= 0``.
            :raises ValueError: If the algebra lacks a multiplication method.

        """
        if n > 0:
            algebra = self._algebra
            if (mult := algebra._mult) is None:
                raise ValueError('Algebra has no multiplication method')
            r = (r1 := self())
            while n > 1:
                r, n = mult(r1, r), n - 1
            return cast(Self, algebra(r))
        msg = f'For a semigroup n>0, but n={n} was given'
        raise ValueError(msg)


class Semigroup[H: Hashable](BaseSet[H]):
    def __init__(
        self,
        mult: Callable[[H, H], H],
        narrow: Callable[[H], H] | None = None,
    ) -> None:
        """
        .. admonition:: init

            :param mult: Associative function ``H X H -> H`` on reps.
            :param narrow: Optional many-to-one function choosing the canonical
                           ``rep`` of each element, like a representative of a coset.

        """
        super().__init__(narrow=narrow)
        self._mult = lambda left, right: compose(partial(mult, left), self._narrow)(
            right
        )

    def __call__(self, rep: H) -> SemigroupElement[H]:
        """
        .. admonition:: call

            Return the unique element of the semigroup with the given ``rep``,
            after narrowing, adding it to the semigroup if not already present.

            :param rep: Representation of the element.
            :returns: The unique element with that narrowed representation.

        """
        rep = self._narrow(rep)
        return cast(
            SemigroupElement[H],
            self._elements.setdefault(
                rep,
                SemigroupElement(rep, self),
            ),
        )
