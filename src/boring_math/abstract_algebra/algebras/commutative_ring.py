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
Commutative Ring
----------------

.. admonition:: Commutative Ring

    Mathematically a Commutative Ring is a Ring whose
    multiplication is commutative.

    .. important::

        **Contract:** CommutativeRing initializer parameters must have

        - **add** closed, commutative and associative on reps
        - **mult** closed, commutative and associative on reps
        - **mult** distributes over **add**,
          ``mult(a, add(b, c)) == add(mult(a, b), mult(a, c))``
        - **one** an identity for **mult**, ``mult(rep, one) == rep``
        - **zero** an identity for **add**, ``add(rep, zero) == rep``
        - **negate** gives additive inverses, ``add(rep, negate(rep)) == zero``
        - **zero** ``!=`` **one**

    .. versionchanged:: 5.2.0

        The initializer takes ``(add, mult, ...)``, matching ``Ring``.
        Previously it took ``(mult, add, ...)``.

"""

from collections.abc import Callable, Hashable
from typing import cast

from .ring import Ring, RingElement

__all__ = ['CommutativeRing', 'CommutativeRingElement']


class CommutativeRingElement[H: Hashable](RingElement[H]):
    def __init__(
        self,
        rep: H,
        algebra: CommutativeRing[H],
    ) -> None:
        super().__init__(rep, cast(Ring[H], algebra))

    def __str__(self) -> str:
        """
        .. admonition:: user string

            Construct string 'CommutativeRingElement<rep_str>' where
            rep_str = str(rep).

            :returns: A string meaningful to an end user.

        """
        return f'CommutativeRingElement<{self._rep!s}>'


class CommutativeRing[H: Hashable](Ring[H]):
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
            :param mult: Closed, commutative and associative function on
                         reps, distributing over ``add``.
            :param one: Representation for multiplicative identity.
            :param zero: Representation for additive identity.
            :param negate: Function mapping element representation to the
                           representation of corresponding negated element.
            :param narrow: Optional many-to-one function choosing the canonical
                           ``rep`` of each element, like a representative of a coset.

        """
        super().__init__(
            mult=mult, add=add, one=one, zero=zero, negate=negate, narrow=narrow
        )

    def __call__(self, rep: H) -> CommutativeRingElement[H]:
        """
        .. admonition:: call

            Return the unique element of the commutative ring with the given ``rep``,
            after narrowing, adding it to the commutative ring if not already present.

            :param rep: Representation of the element.
            :returns: The unique element with that narrowed representation.

        """
        rep = self._narrow(rep)
        return cast(
            CommutativeRingElement[H],
            self._elements.setdefault(
                rep,
                CommutativeRingElement(rep, self),
            ),
        )
