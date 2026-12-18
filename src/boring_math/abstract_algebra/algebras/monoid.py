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
Monoid
------

.. admonition:: Monoid

    Mathematically a Monoid is a Semigroup ``M`` with an identity
    element ``u``,

    ``(∃u ∈ M)(∀m ∈ M)(u*m = m*u = m)``

    When such an identity element exists, it is necessarily unique.

    .. important::

       **Contract:** Monoid initializer parameters must have

       - **mult** closed and associative on reps
       - **one** an identity on reps, ``mult(rep, one) == rep == mult(one, rep)``

"""

from collections.abc import Callable, Hashable
from typing import Self, cast

from .semigroup import Semigroup, SemigroupElement

__all__ = ['Monoid', 'MonoidElement']


class MonoidElement[H: Hashable](SemigroupElement[H]):
    def __init__(
        self,
        rep: H,
        algebra: Monoid[H],
    ) -> None:
        """
        .. admonition:: init

            :param rep: Representation, narrowed by the monoid to the
                        element's canonical ``rep``.
            :param algebra: Monoid to which the element belongs.

        """
        super().__init__(rep, cast(Semigroup[H], algebra))

    def __str__(self) -> str:
        """
        .. admonition:: user string

            Construct the string 'MonoidElement<rep_str>'
            where rep_str = str(rep).

            :returns: A string meaningful to an end user.

        """
        return f'MonoidElement<{self._rep!s}>'

    def __pow__(self, n: int) -> Self:
        """
        .. admonition:: pow

            Raise the element to the power ``n >= 0``.

            :param n: A non-negative integer power.
            :returns: ``self`` raised to the ``n`` power, ``one`` when ``n == 0``.
            :raises ValueError: If ``n < 0``.
            :raises ValueError: If the algebra lacks a multiplication method
                                or an identity element.

        """
        if n >= 0:
            algebra = self._algebra
            if (mult := algebra._mult) is None:
                raise ValueError('Algebra has no multiplication method')
            if (one := algebra._one) is None:
                raise ValueError('Algebra has no multiplicative identity')
            r, r1 = one, self()
            while n > 0:
                r, n = mult(r, r1), n - 1
            return cast(Self, algebra(r))
        msg = f'For a Monoid n>=0, but n={n} was given'
        raise ValueError(msg)


class Monoid[H: Hashable](Semigroup[H]):
    def __init__(
        self,
        mult: Callable[[H, H], H],
        one: H,
        narrow: Callable[[H], H] | None = None,
    ):
        """
        .. admonition:: init

            :param mult: Associative function ``H X H -> H`` on representations.
            :param one: Representation for multiplicative identity.
            :param narrow: Optional many-to-one function choosing the canonical
                           ``rep`` of each element, like a representative of a coset.

        """
        super().__init__(mult=mult, narrow=narrow)
        self._one = self._narrow(one)

    def __call__(self, rep: H) -> MonoidElement[H]:
        """
        .. admonition:: call

            Return the unique element of the monoid with the given ``rep``,
            after narrowing, adding it to the monoid if not already present.

            :param rep: Representation of the element.
            :returns: The unique element with that narrowed representation.

        """
        rep = self._narrow(rep)
        return cast(
            MonoidElement[H],
            self._elements.setdefault(
                rep,
                MonoidElement(rep, self),
            ),
        )
