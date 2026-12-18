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
Ring
----

.. admonition:: Ring

    Mathematically a Ring is an Abelian Group under addition and a
    Monoid under multiplication, with multiplication distributing over
    addition. The additive and multiplicative identities are denoted
    ``zero`` and ``one`` respectively.

    This library requires ``one != zero``. A ring with ``one == zero``
    is the zero ring, which consists of a single element.

    .. caution::

       No assumptions are made whether or not multiplication is
       commutative.

    .. important::

       **Contract:** Ring initializer parameters must have

       - **add** closed, commutative and associative on reps
       - **mult** closed and associative on reps
       - **mult** distributes over **add** on both sides,
         ``mult(a, add(b, c)) == add(mult(a, b), mult(a, c))`` and
         ``mult(add(a, b), c) == add(mult(a, c), mult(b, c))``
       - **one** an identity for **mult**, ``mult(rep, one) == rep == mult(one, rep)``
       - **zero** an identity for **add**, ``add(rep, zero) == rep``
       - **negate** gives additive inverses, ``add(rep, negate(rep)) == zero``
       - **zero** ``!=`` **one**

"""

from collections.abc import Callable, Hashable
from types import NotImplementedType
from typing import Self, cast

from pythonic_fp.fptools.function import compose, partial

from .abelian_group import AbelianGroup, AbelianGroupElement

__all__ = ['Ring', 'RingElement']


class RingElement[H: Hashable](AbelianGroupElement[H]):
    def __init__(
        self,
        rep: H,
        algebra: Ring[H],
    ) -> None:
        super().__init__(rep, cast(AbelianGroup[H], algebra))

    def __str__(self) -> str:
        """
        .. admonition:: user string

            Construct the string 'RingElement<rep_str>'
            where rep_str = str(rep).

            :returns: A string meaningful to an end user.

        """
        return f'RingElement<{self._rep!s}>'

    def __mul__(self, right: object) -> Self | NotImplementedType:
        """
        .. admonition:: mul

            Ring product of two elements, or an integer multiple.

            :param right: An element of the same concrete ring, or an ``int``.
            :returns: The product ``self * right``, for an ``int`` the integer
                      multiple, otherwise ``NotImplemented``.
            :raises ValueError: If ``right`` is an element of a different
                                concrete ring of the same type.
            :raises TypeError: If the algebra lacks a multiplication method.

        """
        if isinstance(right, int):
            return super().__mul__(right)

        if isinstance(right, type(self)):
            algebra = self._algebra
            if algebra is right._algebra:
                if (mult := algebra._mult) is not None:
                    return cast(Self, algebra(mult(self(), right())))
                else:
                    msg = 'Multiplication not defined on the algebra'
                    raise TypeError(msg)
            else:
                msg = 'Multiplication must be between elements of the same concrete algebra'
                raise ValueError(msg)

        return NotImplemented

    def __rmul__(self, left: object) -> Self | NotImplementedType:
        """``n * x`` for an int ``n``; same as ``x * n``."""
        if isinstance(left, int):
            return self.__mul__(left)
        return NotImplemented

    def __pow__(self, n: int) -> Self:
        """
        .. admonition:: pow

            Raise the element to the power ``n >= 0``.

            :param n: A non-negative integer power.
            :returns: ``self`` raised to the ``n`` power, ``one`` when ``n == 0``.
            :raises ValueError: If ``n < 0``.
            :raises ValueError: If the algebra lacks a multiplication method
                                or a multiplicative identity.

        """
        algebra = self._algebra
        if (mult := algebra._mult) is None:
            raise ValueError('Algebra has no multiplication method')
        if (one := algebra._one) is None:
            raise ValueError('Algebra has no multiplicative identity')
        if n >= 0:
            r, r1 = one, self()
            while n > 0:
                r, n = mult(r, r1), n - 1
            return cast(Self, algebra(r))

        msg = f'For a Ring n>=0, but n={n} was given'
        raise ValueError(msg)


class Ring[H: Hashable](AbelianGroup[H]):
    def __init__(
        self,
        add: Callable[[H, H], H],
        mult: Callable[[H, H], H],
        one: H,
        zero: H,
        negate: Callable[[H], H],
        narrow: Callable[[H], H] | None = None,
    ):
        """
        .. admonition:: init

            :param add: Closed, commutative and associative function on reps.
            :param mult: Closed and associative function on reps,
                         distributing over ``add``.
            :param one: Representation for multiplicative identity.
            :param zero: Representation for additive identity.
            :param negate: Function mapping element representation to the
                           representation of corresponding negated element.
            :param narrow: Optional many-to-one function choosing the canonical
                           ``rep`` of each element, like a representative of a coset.

        """
        super().__init__(add=add, zero=zero, negate=negate, narrow=narrow)
        self._one = self._narrow(one)
        self._mult = lambda left, right: compose(partial(mult, left), self._narrow)(right)

    def __call__(self, rep: H) -> RingElement[H]:
        """
        .. admonition:: call

            Return the unique element of the ring with the given ``rep``,
            after narrowing, adding it to the ring if not already present.

            :param rep: Representation of the element.
            :returns: The unique element with that narrowed representation.

        """
        rep = self._narrow(rep)
        return cast(
            RingElement[H],
            self._elements.setdefault(
                rep,
                RingElement(rep, self),
            ),
        )
