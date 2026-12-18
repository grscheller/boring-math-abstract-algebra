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
Group
-----

.. admonition:: Group

    Mathematically a Group is a Monoid ``G`` all of whose elements
    have multiplicative inverses,

    ``(∀g ∈ G)(∃h ∈ G)(g*h = h*g = u)``, where ``u`` is the identity.

    .. caution::

       No assumptions are made whether or not the group is Abelian.

    .. important::

       **Contract:** Group initializer parameters must have

       - **mult** closed and associative on reps
       - **one** an identity on reps, ``mult(rep, one) == rep == mult(one, rep)``
       - **invert** gives inverses,
         ``mult(rep, invert(rep)) == one == mult(invert(rep), rep)``

"""

from collections.abc import Callable, Hashable
from typing import Self, cast

from pythonic_fp.fptools.function import compose

from .monoid import Monoid, MonoidElement

__all__ = ['Group', 'GroupElement']


class GroupElement[H: Hashable](MonoidElement[H]):
    def __init__(
        self,
        rep: H,
        algebra: Group[H],
    ) -> None:
        super().__init__(rep, algebra)

    def __str__(self) -> str:
        """
        .. admonition:: user string

            Construct the string 'GroupElement<rep_str>'
            where rep_str = str(rep).

            :returns: A string meaningful to an end user.

        """
        return f'GroupElement<{self._rep!s}>'

    def __pow__(self, n: int) -> Self:
        """
        .. admonition:: pow

            Raise the element to the integer power ``n``. Negative powers
            use the inverse element.

            :param n: The integer power.
            :returns: ``self`` raised to the ``n`` power, ``one`` when ``n == 0``.
            :raises ValueError: If the algebra lacks a multiplication method,
                                an identity element or an invert function.

        """
        algebra = self._algebra
        if (mult := algebra._mult) is None:
            raise ValueError('Algebra has no multiplication method')
        if (one := algebra._one) is None:
            raise ValueError('Algebra has no multiplicative identity')
        if (invert := algebra._inv) is None:
            raise ValueError('Algebra not invertible')
        if n >= 0:
            r, r1 = one, self()
            while n > 0:
                r, n = mult(r, r1), n - 1
            return cast(Self, algebra(r))
        else:
            r = (r_inv := invert(self()))
            while n < -1:
                r, n = mult(r, r_inv), n + 1
            return cast(Self, algebra(r))


class Group[H: Hashable](Monoid[H]):
    def __init__(
        self,
        mult: Callable[[H, H], H],
        one: H,
        invert: Callable[[H], H],
        narrow: Callable[[H], H] | None = None,
    ):
        """
        .. admonition:: init

            :param mult: Associative function ``H X H -> H`` on representations.
            :param one: Representation for multiplicative identity.
            :param invert: Function ``H -> H`` mapping element representation to
                           the representation of corresponding inverse element.
            :param narrow: Optional many-to-one function choosing the canonical
                           ``rep`` of each element, like a representative of a coset.

        """
        super().__init__(mult=mult, one=one, narrow=narrow)
        self._inv = compose(invert, self._narrow)

    def __call__(self, rep: H) -> GroupElement[H]:
        """
        .. admonition:: call

            Return the unique element of the group with the given ``rep``,
            after narrowing, adding it to the group if not already present.

            :param rep: Representation of the element.
            :returns: The unique element with that narrowed representation.

        """
        rep = self._narrow(rep)
        return cast(
            GroupElement[H],
            self._elements.setdefault(
                rep,
                GroupElement(rep, self),
            ),
        )
