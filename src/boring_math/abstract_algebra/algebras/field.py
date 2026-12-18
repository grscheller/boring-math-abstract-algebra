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
Field
-----

.. admonition:: Field

    Mathematically a Field is a Commutative Ring all of whose non-zero
    elements have multiplicative inverses.

    The field axioms require ``one != zero``.

    .. important::

        **Contract:** Field initializer parameters must have

        - **add** closed, commutative and associative on reps
        - **mult** closed, commutative and associative on reps
        - **mult** distributes over **add**,
          ``mult(a, add(b, c)) == add(mult(a, b), mult(a, c))``
        - **one** an identity for **mult**, ``mult(rep, one) == rep``
        - **zero** an identity for **add**, ``add(rep, zero) == rep``
        - **negate** gives additive inverses, ``add(rep, negate(rep)) == zero``
        - **invert** gives multiplicative inverses of non-zero reps,
          ``mult(rep, invert(rep)) == one`` for ``rep != zero``
        - **zero** ``!=`` **one**

    .. note::

        Unlike ``Ring`` and ``CommutativeRing``, the ``Field``
        initializer takes ``mult`` before ``add``.

"""

from collections.abc import Callable, Hashable
from types import NotImplementedType
from typing import Self, cast

from pythonic_fp.fptools.function import compose

from .commutative_ring import CommutativeRing, CommutativeRingElement

__all__ = ['Field', 'FieldElement']


class FieldElement[H: Hashable](CommutativeRingElement[H]):
    def __init__(
        self,
        rep: H,
        algebra: Field[H],
    ) -> None:
        super().__init__(rep, cast(CommutativeRing[H], algebra))

    def __str__(self) -> str:
        """
        .. admonition:: user string

            Construct the string 'FieldElement<rep_str>'
            where rep_str = str(rep).

            :returns: A string meaningful to an end user.

        """
        return f'FieldElement<{self._rep!s}>'

    def __pow__(self, n: int) -> Self:
        """
        .. admonition:: pow

            Raise the element to the integer power ``n``. Negative powers
            use the multiplicative inverse.

            :param n: The integer power.
            :returns: ``self`` raised to the ``n`` power, ``one`` when ``n == 0``.
            :raises ValueError: If the algebra lacks a multiplication method,
                                a multiplicative identity or an invert function.

            .. note::

                For ``zero`` and ``n < 0``, the user supplied ``invert`` is
                called on ``zero``. Whatever it raises propagates.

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
            r_inv = invert(self())
            r, r1 = r_inv, r_inv
            while n < -1:
                r, n = mult(r, r1), n + 1
            return cast(Self, algebra(r))

    def __truediv__(self, right: object) -> Self | NotImplementedType:
        """
        .. admonition:: truediv

            Divide by an element of the same concrete field,
            ``self * right**-1``.

            :param right: Another element of the same concrete field.
            :returns: The quotient, otherwise ``NotImplemented``.
            :raises ValueError: If ``right`` is an element of a different
                                concrete field of the same type.

            .. note::

                Division by ``zero`` calls the user supplied ``invert`` on
                ``zero``. Whatever it raises is propagated.

        """
        if isinstance(right, type(self)):
            return self * right**-1
        return NotImplemented


class Field[H: Hashable](CommutativeRing[H]):
    def __init__(
        self,
        mult: Callable[[H, H], H],
        add: Callable[[H, H], H],
        one: H,
        zero: H,
        negate: Callable[[H], H],
        invert: Callable[[H], H],
        narrow: Callable[[H], H] | None = None,
    ):
        """
        .. admonition:: init

            :param mult: Closed, commutative and associative function on
                         reps, distributing over ``add``.
            :param add: Closed, commutative and associative function on reps.
            :param one: Representation for multiplicative identity.
            :param zero: Representation for additive identity.
            :param negate: Function mapping element representation to the
                           representation of corresponding negated element.
            :param invert: Function mapping non-zero element representations
                           to their multiplicative inverses.
            :param narrow: Optional many-to-one function choosing the canonical
                           ``rep`` of each element, like a representative of a coset.

        """
        super().__init__(
            mult=mult,
            add=add,
            one=one,
            zero=zero,
            negate=negate,
            narrow=narrow,
        )
        self._inv = compose(invert, self._narrow)

    def __call__(self, rep: H) -> FieldElement[H]:
        """
        .. admonition:: call

            Return the unique element of the field with the given ``rep``,
            after narrowing, adding it to the field if not already present.

            :param rep: Representation of the element.
            :returns: The unique element with that narrowed representation.

        """
        rep = self._narrow(rep)
        return cast(
            FieldElement[H],
            self._elements.setdefault(
                rep,
                FieldElement(rep, self),
            ),
        )
